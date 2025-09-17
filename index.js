#!/usr/bin/env node

const { spawn } = require('child_process');

const args = process.argv.slice(2);
const model = args[args.indexOf('--model') + 1];
const messages = args[args.indexOf('--messages') + 1];
const api_key = args[args.indexOf('--api_key') + 1];

const pythonProcess = spawn('python', [
  '-m',
  'src.solver',
  '--model',
  model,
  '--messages',
  messages,
  '--api_key',
  api_key,
]);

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
