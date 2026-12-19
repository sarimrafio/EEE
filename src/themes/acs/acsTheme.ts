import {defineTheme} from '@astryxdesign/core/theme';
import {neutralTheme} from '@astryxdesign/theme-neutral/built';

/**
 * AC Circuits Studio theme, built on the five-colour palette the site owner chose:
 *   Primary   #a85848  terracotta  - the accent: current page, primary actions, section numbers
 *   Dark      #080808  near-black  - dark-mode page background, light-mode text
 *   Surface   #084858  deep teal   - dark-mode cards and panels
 *   Accent    #d8d8c8  pale sage   - light-mode page background, dark-mode text
 *   Highlight #a8a898  grey sage   - secondary text and borders
 * Everything else is Astryx's neutral theme. Light mode keeps the same hues on the pale
 * sage ground, with the terracotta darkened a step so small text stays readable.
 */
export const acsTheme = defineTheme({
  name: 'acs',
  extends: neutralTheme,
  color: {
    accent: ['#8f4636', '#a85848'],
    neutralStyle: 'warm',
  },
  tokens: {
    '--color-background-body': ['#d8d8c8', '#080808'],
    '--color-background-surface': ['#d8d8c8', '#080808'],
    '--color-background-card': ['#e8e8dc', '#084858'],
    '--color-background-popover': ['#e8e8dc', '#084858'],
    '--color-text-primary': ['#080808', '#d8d8c8'],
    '--color-text-secondary': ['#3d3d34', '#c0c0b0'],
    '--color-text-disabled': ['#6d6d60', '#a8a898'],
    '--color-border': ['#b8b8a6', '#2d6878'],
    '--color-border-emphasized': ['#a8a898', '#3d7a8a'],
    '--color-text-accent': ['#8f4636', '#deb0a0'],
    '--color-background-muted': ['#f1f1e8', '#052f3a'],
  },
  typography: {
    body: {family: 'Inter', fallbacks: 'system-ui, -apple-system, "Segoe UI", sans-serif'},
    heading: {family: 'Inter', fallbacks: 'system-ui, -apple-system, "Segoe UI", sans-serif'},
  },
});
