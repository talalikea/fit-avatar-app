const express = require('express');
const multer = require('multer');
const sharp = require('sharp');
const path = require('path');
const fs = require('fs/promises');
const axios = require('axios');
const FormData = require('form-data');
const cors = require('cors');

const app = express();
app.use(cors());
app.use(express.json({ limit: '50mb' }));

const upload = multer({ storage: multer.memoryStorage() });

const STORAGE_ROOT = path.join(__dirname, 'storage', 'tryon');
const AVATAR_DIR = path.join(STORAGE_ROOT, 'avatar');
const PANTS_DIR = path.join(STORAGE_ROOT, 'pants');

async function ensureDir(dir) {
  try { await fs.access(dir); } catch (e) { await fs.mkdir(dir, { recursive: true }); }
}

const PYTHON_ENGINE_URL = process.env.PYTHON_ENGINE_URL || 'http://localhost:8000';

app.get('/ping', (req, res) => {
  res.json({ status: 'ok' });
});

// Multipart try-on (person + cloth upload)
app.post('/try-on', upload.fields([{ name: 'person' }, { name: 'cloth' }]), async (req, res) => {
  try {
    const personFile = req.files && req.files.person && req.files.person[0];
    const clothFile = req.files && req.files.cloth && req.files.cloth[0];
    if (!personFile || !clothFile) return res.status(400).json({ error: 'person and cloth files required' });

    const personImg = sharp(personFile.buffer).png().ensureAlpha();
    const metadata = await personImg.metadata();

    // resize cloth relative to person
    const clothWidth = Math.round(metadata.width * 0.45);
    const clothHeight = Math.round(metadata.height * 0.45);

    const clothBuffer = await sharp(clothFile.buffer).resize(clothWidth, clothHeight, { fit: 'contain' }).png().toBuffer();

    const left = Math.round(metadata.width * 0.27);
    const top = Math.round(metadata.height * 0.45);

    const composited = await personImg
      .composite([{ input: clothBuffer, left, top }])
      .png()
      .toBuffer();

    res.type('png').send(composited);
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: 'internal' });
  }
});

// Preset try-on — uses files stored on disk (same behavior as the existing Python /try-on/preset)
app.post('/try-on/preset', async (req, res) => {
  try {
    const { avatarFile, pantsFile } = req.body;
    if (!avatarFile) return res.status(400).json({ error: 'No avatarFile provided' });
    if (!pantsFile) return res.status(400).json({ error: 'No pantsFile provided' });

    const avatarPath = path.join(AVATAR_DIR, avatarFile);
    const pantsPath = path.join(PANTS_DIR, pantsFile);

    // ensure storage dirs exist and validate files
    await ensureDir(AVATAR_DIR);
    await ensureDir(PANTS_DIR);

    try {
      await fs.access(avatarPath);
    } catch (e) {
      return res.status(400).json({ error: `Avatar image not found at ${avatarPath}` });
    }
    try {
      await fs.access(pantsPath);
    } catch (e) {
      return res.status(400).json({ error: `Pants image not found at ${pantsPath}` });
    }

    const avatarImg = sharp(avatarPath).png().ensureAlpha();
    const metadata = await avatarImg.metadata();

    const clothWidth = Math.round(metadata.width * 0.45);
    const clothHeight = Math.round(metadata.height * 0.45);

    const pantsBuffer = await sharp(pantsPath).resize(clothWidth, clothHeight, { fit: 'contain' }).png().toBuffer();

    const left = Math.round(metadata.width * 0.27);
    const top = Math.round(metadata.height * 0.45);

    const composited = await avatarImg
      .composite([{ input: pantsBuffer, left, top }])
      .png()
      .toBuffer();

    res.type('png').send(composited);
  } catch (err) {
    console.error(err);
    res.status(400).json({ error: 'file not found or invalid' });
  }
});

// Proxy route for Python ML endpoints (optional): forwards any POST to the Python engine
app.use('/python-proxy', async (req, res) => {
  try {
    const target = PYTHON_ENGINE_URL + req.originalUrl.replace(/^\/python-proxy/, '');
    const axiosConfig = {
      method: req.method,
      url: target,
      headers: { ...req.headers, host: undefined },
      responseType: 'arraybuffer',
      data: req.body,
      maxContentLength: Infinity,
      maxBodyLength: Infinity,
    };

    const response = await axios(axiosConfig);
    // forward content-type
    const contentType = response.headers['content-type'] || 'application/octet-stream';
    res.set('Content-Type', contentType);
    res.status(response.status).send(response.data);
  } catch (err) {
    console.error('proxy error', err.message || err);
    res.status(502).json({ error: 'python proxy failed' });
  }
});

// Explicit ML proxy endpoints (keeps API stable while delegating heavy ML to Python engine)
app.post('/ml/tryon', upload.any(), async (req, res) => {
  try {
    const target = PYTHON_ENGINE_URL + '/try-on';
    const form = new FormData();

    // attach files
    if (req.files) {
      for (const key of Object.keys(req.files)) {
        const arr = req.files[key];
        for (const f of arr) {
          form.append(f.fieldname, f.buffer, { filename: f.originalname, contentType: f.mimetype });
        }
      }
    }

    // attach fields
    for (const k of Object.keys(req.body || {})) {
      form.append(k, req.body[k]);
    }

    const headers = form.getHeaders();
    const response = await axios.post(target, form, {
      headers,
      responseType: 'arraybuffer',
      maxContentLength: Infinity,
      maxBodyLength: Infinity,
    });

    res.set('Content-Type', response.headers['content-type'] || 'application/octet-stream');
    res.status(response.status).send(response.data);
  } catch (err) {
    console.error('ml tryon proxy error', err.message || err);
    res.status(502).json({ error: 'ml tryon proxy failed' });
  }
});

app.post('/ml/preset', async (req, res) => {
  try {
    const target = PYTHON_ENGINE_URL + '/try-on/preset';
    const response = await axios.post(target, req.body, {
      headers: { 'Content-Type': 'application/json' },
      responseType: 'arraybuffer',
      maxContentLength: Infinity,
      maxBodyLength: Infinity,
    });
    res.set('Content-Type', response.headers['content-type'] || 'application/octet-stream');
    res.status(response.status).send(response.data);
  } catch (err) {
    console.error('ml preset proxy error', err.message || err);
    res.status(502).json({ error: 'ml preset proxy failed' });
  }
});

const port = process.env.PORT || 8000;
app.listen(port, () => console.log(`Unified Node backend listening on ${port}`));
