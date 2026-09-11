import type { Config } from 'tailwindcss'

export default <Partial<Config>>{
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        // Semantic tokens backed by CSS variables in assets/css/main.css.
        // The `rgb(var(--x) / <alpha-value>)` form keeps opacity modifiers
        // like `bg-raised/50` working.
        surface: 'rgb(var(--c-surface) / <alpha-value>)',
        raised: 'rgb(var(--c-raised) / <alpha-value>)',
        muted: 'rgb(var(--c-muted) / <alpha-value>)',
        content: 'rgb(var(--c-content) / <alpha-value>)',
        'content-muted': 'rgb(var(--c-content-muted) / <alpha-value>)',
        'content-subtle': 'rgb(var(--c-content-subtle) / <alpha-value>)',
        edge: 'rgb(var(--c-edge) / <alpha-value>)',
        accent: 'rgb(var(--c-accent) / <alpha-value>)',
        'accent-soft': 'rgb(var(--c-accent-soft) / <alpha-value>)',
        highlight: 'rgb(var(--c-highlight) / <alpha-value>)',
        'highlight-content': 'rgb(var(--c-highlight-content) / <alpha-value>)'
      },
      fontFamily: {
        sans: ['Inter', 'IBM Plex Sans Thai', 'ui-sans-serif', 'system-ui', 'sans-serif']
      }
    }
  }
}
