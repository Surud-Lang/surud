#!/usr/bin/env node
'use strict';

const { spawnSync } = require('node:child_process');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');

function run(source, events) {
  if (typeof source !== 'string' || Buffer.byteLength(source) > 8192) {
    throw new TypeError('Expected Surud source of at most 8192 bytes');
  }
  if (!Array.isArray(events) || events.length > 32 ||
      !events.every(row => Array.isArray(row) && row.length >= 1 &&
        row.length <= 4 && row.every(Number.isSafeInteger))) {
    throw new TypeError('Expected up to 32 rows of 1–4 safe integers');
  }
  const proc = spawnSync('python3', ['-I', '-S', '-B', join(__dirname, 'bridge.py')], {
    input: JSON.stringify([source, events]), encoding: 'utf8', timeout: 5000
  });
  if (proc.error?.code === 'ENOENT') throw new Error('Install Python 3.11+ as python3');
  if (proc.error) throw proc.error;
  if (proc.status !== 0) throw new Error(proc.stderr.trim() || 'Surud execution failed');
  const result = JSON.parse(proc.stdout);
  if (!result.outputs.every(Number.isSafeInteger)) {
    throw new RangeError('Output exceeds the JavaScript safe integer range');
  }
  return result;
}

exports.run = run;

if (require.main === module) {
  try {
    if (process.argv.length !== 3) throw new Error('Usage: surud program.surud < events.json');
    const source = readFileSync(process.argv[2], 'utf8');
    const events = JSON.parse(readFileSync(0, 'utf8'));
    console.log(JSON.stringify(run(source, events).outputs));
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}
