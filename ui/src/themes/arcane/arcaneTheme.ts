// The lab's look, from Admino's direction (2026-12-05): a dark-fantasy alchemist's lab in another
// dimension. Rune-carved stone, deep shadow, vivid spectral glow. Dark only.
import {defineTheme} from '@astryxdesign/core/theme';
import {neutralTheme} from '@astryxdesign/theme-neutral/built';

export const colorModes = ['dark'];

export const arcaneTheme = defineTheme({
  name: 'arcane',
  extends: neutralTheme,
  typography: {
    body: {family: 'Alegreya Sans', fallbacks: 'Georgia, serif'},
    heading: {family: 'Cinzel', fallbacks: 'Georgia, serif'},
  },
  radius: {base: 2, multiplier: 1},
  tokens: {
    '--color-background-body': '#07060c',
    '--color-background-surface': '#13101c',
    '--color-background-card': '#1b1627',
    '--color-background-muted': '#231c33',
    '--color-border': '#382c4d',
    '--color-border-emphasized': '#5c4a7a',
    '--color-text-primary': '#efe6d2',
    '--color-text-secondary': '#b3a8c4',
    '--color-accent': '#6fe8c8',
    '--color-on-accent': '#07060c',
    '--color-text-accent': '#8ff2d6',
  },
});
