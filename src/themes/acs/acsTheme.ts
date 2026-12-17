import {defineTheme} from '@astryxdesign/core/theme';
import {neutralTheme} from '@astryxdesign/theme-neutral/built';

/**
 * AC Circuits Studio theme: one gold accent on near-black (dark) or warm paper (light).
 * Everything else is Astryx's neutral theme. The gold carries meaning: the accent is
 * for the current page, primary actions and section numbers, nothing decorative.
 */
export const acsTheme = defineTheme({
  name: 'acs',
  extends: neutralTheme,
  color: {
    accent: ['#8a6500', '#e8b923'],
    neutralStyle: 'warm',
  },
  tokens: {
    '--color-background-body': ['#faf8f3', '#09090b'],
    '--color-background-surface': ['#ffffff', '#121215'],
    '--color-background-card': ['#ffffff', '#121215'],
  },
  typography: {
    body: {family: 'Inter', fallbacks: 'system-ui, -apple-system, "Segoe UI", sans-serif'},
    heading: {family: 'Inter', fallbacks: 'system-ui, -apple-system, "Segoe UI", sans-serif'},
  },
});
