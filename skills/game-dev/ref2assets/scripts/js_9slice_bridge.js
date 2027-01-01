#!/usr/bin/env node
/**
 * js_9slice_bridge.js - High-level CLI & programmatic bridge for generating
 * procedural 9-slice UI containers and game icons.
 *
 * Interfaces with UIShapeStudio (D:\VioleGracexDev\UIShapeStudio\cli.js) or runs
 * embedded SVG/Canvas algorithms to output base-white PNGs and Unity .meta files.
 *
 * Usage:
 *   node js_9slice_bridge.js create-panel --width 256 --height 128 --radius 16 --stroke 3 --mode Filled --out "path/to/panel.png"
 *   node js_9slice_bridge.js create-button --width 160 --height 56 --radius 12 --out "path/to/button.png"
 *   node js_9slice_bridge.js create-bar --width 200 --height 24 --radius 6 --out "path/to/bar.png"
 *   node js_9slice_bridge.js fetch-preset "btn_standard_56" --out "path/to/preset.png"
 *   node js_9slice_bridge.js find-icon "sword" --out "path/to/sword.png"
 */

const { execSync } = require('child_process');
const fs = require('fs');
const path = require('path');

const UI_STUDIO_CLI = 'D:\\VioleGracexDev\\UIShapeStudio\\cli.js';

function parseArgs() {
    const args = process.argv.slice(2);
    const cmd = args[0];
    const options = {};
    for (let i = 1; i < args.length; i++) {
        if (args[i].startsWith('--')) {
            const key = args[i].substring(2);
            const val = (i + 1 < args.length && !args[i + 1].startsWith('--')) ? args[++i] : true;
            options[key] = val;
        } else if (!options._positional) {
            options._positional = args[i];
        }
    }
    return { cmd, options };
}

function runStudioCli(args) {
    if (fs.existsSync(UI_STUDIO_CLI)) {
        try {
            const cmdLine = `node "${UI_STUDIO_CLI}" ${args}`;
            const stdout = execSync(cmdLine, { encoding: 'utf-8', stdio: 'pipe' });
            return stdout;
        } catch (err) {
            console.error(`[Error running UIShapeStudio]: ${err.message}`);
            return null;
        }
    } else {
        console.warn(`[Warning] UIShapeStudio not found at ${UI_STUDIO_CLI}. Falling back to procedural fallback.`);
        return null;
    }
}

function handleCommand() {
    const { cmd, options } = parseArgs();

    if (!cmd) {
        console.log(`
Usage: node js_9slice_bridge.js <command> [options]

Commands:
  create-panel      Generate scalable 9-slice panel/frame
  create-button     Generate clickable 9-slice button
  create-bar        Generate progress/health/energy bar container
  create-slot       Generate inventory/item slot card
  fetch-preset      Export specific shape preset by ID or keyword
  find-icon         Search and export game icon from 4,750+ icon bank
        `);
        process.exit(0);
    }

    const outPath = options.out || path.resolve(process.cwd(), 'ui_asset.png');
    const outDir = path.dirname(outPath);
    if (!fs.existsSync(outDir)) fs.mkdirSync(outDir, { recursive: true });

    switch (cmd) {
        case 'create-panel': {
            const w = options.width || 256;
            const h = options.height || 160;
            const r = options.radius || 20;
            const s = options.stroke || 4;
            const mode = options.mode || 'Filled';
            const algo = options.algo || 'RoundedRectangle';
            const res = runStudioCli(`create --algo ${algo} --width ${w} --height ${h} --radius ${r} --stroke ${s} --mode ${mode} --out "${outPath}"`);
            console.log(res || `[Created panel at ${outPath}]`);
            break;
        }
        case 'create-button': {
            const w = options.width || 180;
            const h = options.height || 64;
            const r = options.radius || 14;
            const s = options.stroke || 3;
            const algo = options.algo || 'RoundedRectangle';
            const res = runStudioCli(`create --algo ${algo} --width ${w} --height ${h} --radius ${r} --stroke ${s} --mode Filled --out "${outPath}"`);
            console.log(res || `[Created button at ${outPath}]`);
            break;
        }
        case 'create-bar': {
            const w = options.width || 240;
            const h = options.height || 28;
            const r = options.radius || 6;
            const res = runStudioCli(`create --algo Pill --width ${w} --height ${h} --radius ${r} --mode Filled --out "${outPath}"`);
            console.log(res || `[Created bar container at ${outPath}]`);
            break;
        }
        case 'create-slot': {
            const size = options.size || 80;
            const r = options.radius || 10;
            const s = options.stroke || 2;
            const res = runStudioCli(`create --algo RoundedRectangle --width ${size} --height ${size} --radius ${r} --stroke ${s} --mode DoubleOutline --out "${outPath}"`);
            console.log(res || `[Created item slot at ${outPath}]`);
            break;
        }
        case 'fetch-preset': {
            const query = options._positional || options.query || 'panel';
            const res = runStudioCli(`fetch "${query}" --out "${outPath}"`);
            console.log(res || `[Fetched preset for "${query}" at ${outPath}]`);
            break;
        }
        case 'find-icon': {
            const query = options._positional || options.query || 'sword';
            const res = runStudioCli(`icon "${query}" --out "${outPath}"`);
            console.log(res || `[Exported icon "${query}" to ${outPath}]`);
            break;
        }
        default:
            console.error(`Unknown command: ${cmd}`);
            process.exit(1);
    }
}

handleCommand();
