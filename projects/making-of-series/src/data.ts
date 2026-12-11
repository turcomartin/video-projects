// Every line here comes from the repo (PRs, skill files, real script output in evidence/).
export type Media =
  | { kind: 'img'; src: string; blur?: boolean }
  | { kind: 'video'; src: string; blur?: boolean }
  | { kind: 'split'; a: string; b: string; la: string; lb: string }
  | { kind: 'term'; lines: string[]; hi?: number; bg?: string }
  | { kind: 'card'; title: string; lines: string[]; foot?: string };

export type Chapter = {
  date: string;
  pr: string;
  problem: string;
  you: string;
  claude: string;
  media: Media;
  num: string;
  label: string;
  skills: string[]; // skills that join the list at +8 s
};

export const SKILLS = [
  'apple-show-video',
  'logo-write-on',
  'blender-3d-shot',
  'video-producer',
  'video-critique',
  'sound-designer',
  'asset-library',
];

export const CHAPTERS: Chapter[] = [
  {
    date: '5 Dec', pr: 'first commit',
    problem: 'I needed a reel of my website.',
    you: 'Keynote style. 22 seconds. Cuts on the beat.',
    claude: 'Wrote 6 Remotion scenes and the music as code.',
    media: { kind: 'img', src: 'media/site.jpg' },
    num: '22 s', label: 'first reel, from one prompt',
    skills: ['apple-show-video'],
  },
  {
    date: '6 Dec', pr: 'PR #1, #2',
    problem: 'Could it make real glass in 3D?',
    you: 'A bottle reveal. Then: a new end card.',
    claude: 'Built the bottle in Blender code. Rendered in 4 parallel chunks.',
    media: { kind: 'video', src: 'media/coke-blur.mp4', blur: true },
    num: '300', label: '3D frames, about 30 s each',
    skills: [],
  },
  {
    date: '6 Dec', pr: 'PR #3, #4',
    problem: 'The logo lost its holes.',
    you: 'Never again. Make it a rule.',
    claude: 'Wrote the rule, a pixel compare and a critique agent into skills.',
    media: {
      kind: 'card', title: 'Rule 2: keep the holes',
      lines: ['The holes are part of the logo.', 'Count them in the reference before you start.'],
      foot: 'logo-write-on/SKILL.md',
    },
    num: '2 skills', label: 'lessons become rules',
    skills: ['logo-write-on', 'blender-3d-shot'],
  },
  {
    date: '7 Dec', pr: 'PR #5, #6',
    problem: '"Too bright." But how much?',
    you: 'Measure before you look.',
    claude: 'Wrote qc_frames.py. It found the clipped frame.',
    media: {
      kind: 'term', bg: 'media/dunkin-300.jpg', hi: 2,
      lines: [
        '$ python3 qc_frames.py dunkin-box.mp4 --every 150',
        'frame00150  clip  0.0%  p99   0',
        'frame00300  clip 20.3%  p99 226',
        'frame00450  clip  0.0%  p99 127',
      ],
    },
    num: '20.3 %', label: 'clipped. Fix: -1.5 stops',
    skills: ['video-producer'],
  },
  {
    date: '9 Dec', pr: 'PR #7',
    problem: 'Same notes every round: "no hook".',
    you: 'I write the Director’s card. Nothing starts before it.',
    claude: 'Runs 8 critic agents. One merged fix list.',
    media: {
      kind: 'card', title: 'Director’s card',
      lines: ['IDEA  You direct, Claude crafts.', 'FEELING  This is a serious tool.', 'MOOD  Keynote, bright reveal.'],
      foot: 'PASS: Director’s card complete and approved',
    },
    num: '8 critics', label: 'creative, CG, colour, sound and more',
    skills: ['video-critique', 'sound-designer'],
  },
  {
    date: '10 Dec', pr: 'PR #8, #9',
    problem: '1.5 hours of 3D. Score: 5/10.',
    you: 'Is it good enough for a paid ad?',
    claude: 'Changed the method: 3 hero stills, animated in the edit.',
    media: { kind: 'split', a: 'media/lolli-v1.mp4', b: 'media/lolli-v2.mp4', la: 'v1: 3D, 1.5 h', lb: 'v2: stills, 12 min' },
    num: '12 min', label: 'instead of 1.5 h, and cleaner',
    skills: [],
  },
  {
    date: '11 Dec', pr: 'PR #10, #11',
    problem: 'We built a globe from zero.',
    you: 'Reuse before you build.',
    claude: 'Catalogued every asset. A check runs on each one.',
    media: {
      kind: 'term', hi: 2,
      lines: ['$ python3 check_assets.py --fetch', '11 entries in ASSETS.md', 'PASS'],
    },
    num: '11 assets', label: 'from 8 films, ready to reuse',
    skills: ['asset-library'],
  },
];

// Real output, copied from evidence/ (see README).
export const PASS_WALL = [
  ['check_director_card.py', 'PASS'],
  ['check_assets.py --fetch', 'PASS'],
  ['analyze_audio.py music.wav', '0 FAIL'],
  ['qc_frames.py', 'measured'],
];

export const MOSAIC: { src: string; video?: boolean; blur?: boolean; label: string }[] = [
  { src: 'media/portfolio-3.jpg', label: 'portfolio' },
  { src: 'media/openkx.jpg', label: 'openkx' },
  { src: 'media/coke-blur.mp4', video: true, blur: true, label: 'bottle' },
  { src: 'media/dunkin-blur.mp4', video: true, blur: true, label: 'donut box' },
  { src: 'media/voleurs.mp4', video: true, label: 'VOLEURS' },
  { src: 'media/lolli-v2.mp4', video: true, label: 'lollipop' },
  { src: 'media/tk-blur.mp4', video: true, blur: true, label: 'airline' },
  { src: 'media/chiara-blur.jpg', blur: true, label: 'lifestyle' },
];
