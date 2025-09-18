#!/usr/bin/env node

const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const challengeJson = fs.readFileSync(0, 'utf-8');

const pythonProcess = spawn('python', [
  '-m',
  'src.cli',
]);

pythonProcess.stdin.write(challengeJson);
pythonProcess.stdin.end();

pythonProcess.stdout.on('data', (data) => {
  console.log(`${data}`);
});

pythonProcess.stderr.on('data', (data) => {
  console.error(`stderr: ${data}`);
});

pythonProcess.on('close', (code) => {
  if (code !== 0) {
    console.log(`python process exited with code ${code}`);
  }
});
