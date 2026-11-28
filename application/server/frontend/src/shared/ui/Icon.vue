<script setup lang="ts">
defineProps<{ name: string }>()
const paths: Record<string, string> = {
  projects: 'M3 7h7l2 2h9v10H3z M3 7V5h7l2 2',
  pipeline: 'M5 5h4v4H5z M15 15h4v4h-4z M7 9v8h8 M9 7h8v8',
  runs: 'm9 5 10 7-10 7z', delivery: 'M4 8h16v12H4z M3 4h18v4H3z M10 12h4',
  agents: 'M4 4h16v12H4z M8 20h8 M12 16v4 M7 8h10 M7 12h5',
  users: 'M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2 M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8 M22 21v-2a4 4 0 0 0-3-3.87 M16 3.13a4 4 0 0 1 0 7.75',
  extensions: 'M8 3h8v5h5v8h-5v5H8v-5H3V8h5z',
  settings: 'M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8 M12 2v3 M12 19v3 M2 12h3 M19 12h3 M5 5l2 2 M17 17l2 2 M5 19l2-2 M17 7l2-2',
  menu: 'M4 6h16 M4 12h16 M4 18h16', search: 'M21 21l-5-5 M10 3a7 7 0 1 0 0 14 7 7 0 0 0 0-14',
  chevron: 'm9 5 7 7-7 7', refresh: 'M20 7v5h-5 M4 17v-5h5 M6 6a8 8 0 0 1 13 3 M18 18a8 8 0 0 1-13-3',
  user: 'M20 21v-2a7 7 0 0 0-14 0v2 M13 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8',
  close: 'm6 6 12 12 M6 18 18 6', logout: 'M9 4H4v16h5 M13 8l4 4-4 4 M8 12h13',
}
</script>
<template><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path :d="paths[name] ?? paths.projects" /></svg></template>
