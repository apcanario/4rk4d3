// Planted faults: a change of the app that a person could see or feel. npm run front -- plant puts each one in the files that the
// test serves, never on the disk, and looks if the record finds it.
const file = (name) => (from, to) => ({ [name]: (t) => t.replace(from, to) });
const pixel = file('shared/pixel.js'), bricks = file('games/bricks/bricks.js'), pool = file('games/pool/pool.js'), hub = file('hub/main.js'), css = file('shared/theme.css'), haptics = file('shared/haptics.js'), life = file('hub/life.js'), sw = file('sw.js'), engine = (name) => file(`engines/${name}.js`);
export const PLANTS = [
  // ---- the pixel stage ----
  { name: 'the scale is one step smaller', files: engine('stage')('Math.floor(W / width)', 'Math.floor(W / width) - 1'), runs: ['hub: big'] },
  { name: 'the picture is 1 pixel to the right', files: engine('stage')('x: Math.floor((W', 'x: 1 + Math.floor((W'), runs: ['hub: small'] },
  { name: 'the last column at the right is not drawn', files: engine('stage')('right, W - right]', 'right, W - right - 1]'), runs: ['hub: big'] },
  { name: 'the strip above the picture begins at the side of the screen', files: engine('stage')('[0, w, x, w * k]]', '[0, w, top < y ? 0 : x, w * k]]'), runs: ['pool: a played run, big'] },
  { name: 'the width of a real phone is read from the page and not from the screen', files: engine('stage')('toW = sure ? exact.inlineSize', 'toW = sure ? Math.round(canvas.clientWidth * ratio)'), runs: ['sizes: a real phone'] },
  { name: 'after a turn the canvas is empty until the next frame', files: engine('stage')('    render();   ', '    requestAnimationFrame(render);   '), runs: ['bricks: the phone is turned'] },
  { name: 'a finger is read half a pixel to the side', files: engine('stage')('- size.x)', '- size.x + size.k / 2)'), runs: ['pool: pulls'] },
  // ---- the hub ----
  { name: 'the hub draws 25 frames in a second', files: life('fps: 20', 'fps: 25'), runs: ['hub: screens'] },
  { name: 'the hub lets a frame come 2 ms early', files: hub('now - lastFrame < 1000 / LIFE.fps', 'now - lastFrame < 1000 / LIFE.fps - 2'), runs: ['hub: screens'] },
  { name: 'the hub goes on behind the game', files: hub('(game && game.shown)) loop.drop()', 'false) loop.drop()'), runs: ['hub: opens a game'] },
  { name: 'a card opens when the finger lifts beside it', files: hub('if (hit && hit === was &&', 'if (was &&'), runs: ['hub: a card'] },
  { name: 'back leaves the game open', files: hub('if (game && game.shown) {\n    discard();', 'if (game && game.shown) {'), runs: ['hub: opens a game'], stuck: true },
  { name: 'reduced motion is not read', files: hub('if (still.matches || ', 'if ('), runs: ['hub: reduced motion'] },
  { name: 'the frame of a game is 1 px lower', files: css('iframe.game {\n  position: fixed;\n  inset: 0;', 'iframe.game {\n  position: fixed;\n  inset: 1px 0 0;'), runs: ['hub: opens a game'] },
  // ---- the games ----
  { name: 'Bricks begins 1 frame later after a touch', files: bricks('resumeDelayMs: 250', 'resumeDelayMs: 266'), runs: ['bricks: a finger'] },
  { name: 'Bricks does not stop when the finger lifts', files: bricks('if (pointers.size === 0) pause();', ''), runs: ['bricks: a finger'] },
  { name: 'Bricks goes on after another app', files: bricks("if (document.visibilityState === 'hidden') sleep();", "if (document.visibilityState === 'hidden') { /* no */ }"), runs: ['bricks: behind'] },
  { name: 'Bricks asks for frames while it is paused', files: bricks("return mode !== 'paused';", 'return true;'), runs: ['bricks: a finger'] },
  { name: 'the paddle needs 1 percent more travel', files: pixel('thumbTravel: 0.28', 'thumbTravel: 0.2828'), runs: ['bricks: two fingers'] },
  { name: 'Pool forgets the time while it was behind', files: pool('frames.poke()) last = performance.now();', 'frames.poke()) { /* no */ }'), runs: ['pool: behind'] },
  { name: 'Pool stops one frame early', files: pool('return busy(now);', 'return busy(now) && world.sinceShot < 3;'), runs: ['pool: pulls'] },
  { name: 'the sand of Pool lies in other places', files: engine('random')('0x6D2B79F5', '0x6D2B79F7'), runs: ['pool: pulls'] },
  { name: 'the engine forgets the frame that was asked for while it draws', files: engine('stage')('asked = 0;\n    try', 'try'), runs: ['bricks: a finger'] },
  { name: 'one error stops the hub for good', files: engine('stage')('finally { if (on) poke(); }', 'finally { /* no */ } if (on) poke();'), runs: ['hub: an error'] },
  { name: 'Bricks does not hear a change of colours behind another app', files: bricks('  retheme();\n  bg = null;', '  if (document.hidden) return;\n  retheme();\n  bg = null;'), runs: ['bricks: turned'] },
  { name: 'a turn behind another app is lost', files: engine('stage')('if (!w || !h) return;', 'if (!w || !h || document.hidden) return;'), runs: ['hub: turned', 'bricks: turned', 'pool: turned'] },
  { name: 'Pool does not hear that the page is back from the memory', files: pool("addEventListener('pageshow', () => { aim", "addEventListener('pageshow', (e) => { if (e.persisted) return; aim"), runs: ['pool: behind'] },
  { name: 'a frame that was taken back goes on in a loop', files: engine('stage')('drop() { on = false;', 'drop() { on = true;'), runs: ['bricks: behind'] },
  { name: 'a frame that was taken back is drawn', files: engine('stage')('if (asked) cancelAnimationFrame(asked); asked = 0;', ''), runs: ['bricks: behind', 'pool: behind'] },
  // ---- vibration ----
  { name: 'a pot vibrates 23 ms and not 24', files: pool('hapticPotMs: 24', 'hapticPotMs: 23'), runs: ['pool: a played run, small'] },
  { name: 'two vibrations can be 30 ms apart', files: engine('haptics-native')('LEAST = 40', 'LEAST = 30'), runs: ['bricks: a played run', 'pool: a played run'] },
  { name: 'in the Android app the browser vibrates', files: haptics('0, nativeHaptics()', '0'), runs: ['vibration: app'] },
  // ---- no network ----
  { name: 'a folder without its slash is not found', files: sw('return Response.redirect(folder.href, 301)', 'return Response.error()'), runs: ['offline'] },
  { name: 'one file is not in the cache', files: sw("  './games/pool/sim.js',\n", ''), runs: ['offline'] },
];
