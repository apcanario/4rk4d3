// Three faults on purpose, for tests/types.test.mjs. No page loads this file.
import { speedOf } from '../../games/pool/sim.js';

speedOf({ vx: 1, vy: 1 }).toFixd(1);
Math.max('one');
document.querySelector('p').vibrate(5);
