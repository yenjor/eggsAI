const fs = require('node:fs/promises');
const path = require('node:path');
const mysql = require('mysql2/promise');
require('dotenv').config({ quiet: true });

async function runSqlFile(connection, filePath) {
  const sql = await fs.readFile(filePath, 'utf8');
  await connection.query(sql);
}

async function main() {
  const connection = await mysql.createConnection({
    host: process.env.DB_HOST || '127.0.0.1',
    port: Number(process.env.DB_PORT || 3306),
    user: process.env.DB_USER || 'root',
    password: process.env.DB_PASSWORD || '',
    multipleStatements: true
  });

  try {
    const sqlDir = path.join(__dirname, '..', 'sql');
    await runSqlFile(connection, path.join(sqlDir, 'schema.sql'));
    await runSqlFile(connection, path.join(sqlDir, 'seed.sql'));
    console.log('MySQL schema and seed data are ready.');
  } finally {
    await connection.end();
  }
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
