const path = require('node:path');
const express = require('express');
const cors = require('cors');
const helmet = require('helmet');
require('dotenv').config({ quiet: true });

const dashboardRouter = require('./src/routes/dashboard');
const aiRouter = require('./src/routes/ai');

const app = express();
const port = Number(process.env.PORT || 3000);
const rootDir = __dirname;

app.use(helmet({
  contentSecurityPolicy: false
}));
app.use(cors());
app.use(express.json({ limit: '1mb' }));

app.get('/health', (_req, res) => {
  res.json({ ok: true, service: 'egg-trade-center-demo', time: new Date().toISOString() });
});

app.use('/api/dashboard', dashboardRouter);
app.use('/api/ai', aiRouter);
app.use(express.static(rootDir, {
  extensions: ['html'],
  maxAge: '5m'
}));

app.use((req, res) => {
  res.status(404).json({ error: `Route not found: ${req.method} ${req.path}` });
});

app.use((error, _req, res, _next) => {
  console.error(error);
  res.status(500).json({ error: error.message || 'Internal server error' });
});

app.listen(port, () => {
  console.log(`Egg trade dashboard server listening at http://localhost:${port}`);
});
