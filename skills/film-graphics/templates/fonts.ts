// fonts.ts: load the film's shipped fonts and hold the render until they are usable, so that no frame is ever
// captured in a fallback face. Copy to src/vfx/fonts.ts. Put the font files (freely licensed, each beside its
// licence text) in public/fonts/ and list them here under family names of their own.
import {cancelRender, continueRender, delayRender, staticFile} from 'remotion';

const faces: [family: string, file: string, descriptors: FontFaceDescriptors][] = [
  // EDIT: one row per font file. Examples:
  // ['VfxMono', 'fonts/JetBrainsMono-Bold.ttf', {weight: '700'}],
  // ['VfxDisplay', 'fonts/Archivo-Variable.ttf', {weight: '100 900', stretch: '62% 125%'}],
];

// The CSS font-family values layers use. Never name a system font: it differs from machine to machine.
export const mono = 'VfxMono';
export const display = 'VfxDisplay';

let started = false;
// Call once at the top of every entry file and of the file that mounts the layers.
export const loadVfxFonts = () => {
  if (started || typeof document === 'undefined') return;
  started = true;
  for (const [family, file, descriptors] of faces) {
    const handle = delayRender('Loading font ' + family);
    new FontFace(family, `url("${staticFile(file)}")`, descriptors).load().then((face) => {
      // Some DOM typings omit FontFaceSet.add.
      (document.fonts as unknown as {add(f: FontFace): void}).add(face);
      continueRender(handle);
    }).catch((err) => cancelRender(err));
  }
};
