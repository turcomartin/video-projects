// Every line here is real: the user's own words in this session, the approved Director's card,
// the README method table, or script output saved in evidence/ (columns cut for phone size,
// values unchanged).
export type Screen =
  | { kind: 'term'; lines: string[]; hi?: number[] }
  | { kind: 'card'; title: string; lines: string[]; foot?: string }
  | { kind: 'table'; head: string[]; rows: string[][]; hi?: number }
  | { kind: 'img'; src: string; quote?: string };

export type Step = {
  station: string; // label on the step map
  title: string;
  skill: string;
  you: string;
  claude: string;
  screen: Screen;
  num: string;
  label: string;
  focus: [number, number]; // camera target in the screen, % x and % y
  zoom?: number; // how far the camera pushes in (default 1.5)
};

export const IDEA_QUOTE =
  '“Nicely animated short tutorials, with steps, questions and how we are leveraging Claude.”';

export const STEPS: Step[] = [
  {
    station: 'Card', title: 'Write the Director’s card', skill: 'video-producer',
    you: 'Answer 7 questions. Approve.',
    claude: 'Flags conflicts. Blocks work until PASS.', focus: [6, 82],
    screen: {
      kind: 'card', title: 'Director’s card',
      lines: [
        'IDEA  Idea to video, step by step.',
        'FEELING  This is a serious tool.',
        'IMAGE  The step map.',
        'APPROVED  “I approve the new card”',
      ],
      foot: 'PASS: Director’s card complete and approved',
    },
    num: 'PASS', label: 'no work starts before this',
  },
  {
    station: 'Method', title: 'Choose the method', skill: 'asset-library',
    you: 'Choose the trade-off.',
    claude: 'Compares methods by score and time per fix.', focus: [6, 38],
    screen: {
      kind: 'table', head: ['Method', 'Ceiling', 'Per fix'], hi: 0,
      rows: [['Remotion edit', '8–8.5', '~5 min'], ['Screen recording', '6–7', '30+ min'], ['3D studio set', '~8', '1–2 h']],
    },
    num: '5 min', label: 'per fix, so 3–4 critique rounds fit',
  },
  {
    station: 'Plan', title: 'Shot list and sound', skill: 'sound-designer',
    you: 'Approve the timing.',
    claude: 'Writes the shot list and music as code.', focus: [6, 70],
    screen: {
      kind: 'term', hi: [4],
      lines: [
        '$ python3 analyze_audio.py music.wav --hits 3,43',
        'Integrated loudness  PASS  -14.3 LUFS',
        'True peak            PASS  -1.68 dBTP',
        'Hit 3.0 s            PASS  onset 0.24 fr',
        '0 FAIL',
      ],
    },
    num: '0 FAIL', label: 'music checked before the edit',
  },
  {
    station: 'Previz', title: 'See it rough, first', skill: 'apple-show-video',
    you: 'Watch on your phone. One note.',
    claude: 'Renders the whole film rough first.', focus: [6, 85], zoom: 1.25,
    screen: {
      kind: 'img', src: 'media/previz-v1-contact.png',
      quote: '“I want to show how someone else can go from an idea to a video”',
    },
    num: '1 note', label: 'a story note goes back to the card',
  },
  {
    station: 'Render', title: 'Render in parts', skill: 'video-producer',
    you: 'Decide what changes.',
    claude: 'Renders in parts. Resumes after a stop.', focus: [6, 75],
    screen: {
      kind: 'term', hi: [4],
      lines: ['$ npx remotion render Film previz-v2.mp4', 'h264  540×960  2700 frames', 'duration  90.005 s', '', 'real  1m36.031s'],
    },
    num: '96 s', label: 'to render 90 s of previz',
  },
  {
    station: 'Measure', title: 'Measure before you look', skill: 'video-producer',
    you: 'Ask: is it too bright?',
    claude: 'Measures every frame in numbers.', focus: [6, 52],
    screen: {
      kind: 'term', hi: [2],
      lines: [
        '$ python3 qc_frames.py previz.mp4 --every 450',
        'frame00450  clip 14.7%  white 0.1%  p99 229',
        'frame00900  clip 18.0%  white 0.1%  p99 222',
        'frame01350  clip 18.3%  white 0.1%  p99 233',
      ],
    },
    num: '0.1 %', label: 'white: no lost detail (clip is white text)',
  },
  {
    station: 'Critique', title: 'Critique rounds', skill: 'video-critique',
    you: 'Ask: is it ready to post?',
    claude: '8 critic agents. One fix list.', focus: [6, 50],
    screen: {
      kind: 'card', title: '8 critic roles',
      lines: [
        'Creative director · CG supervisor',
        'Anatomy and realism · Continuity editor',
        'Colorist · Brand and product',
        'Sound designer · Scroll-test viewer',
      ],
      foot: 'round 1 runs on this cut',
    },
    num: '8 critics', label: 'one merged fix list',
  },
  {
    station: 'Deliver', title: 'Deliver and reuse', skill: 'asset-library',
    you: 'Watch the final. Say “ship”.',
    claude: 'Runs delivery checks. Files assets for reuse.', focus: [6, 62],
    screen: {
      kind: 'term', hi: [2],
      lines: ['$ python3 check_assets.py --fetch', '11 entries in ASSETS.md', 'PASS'],
    },
    num: 'PASS', label: 'ready for the next idea',
  },
];
