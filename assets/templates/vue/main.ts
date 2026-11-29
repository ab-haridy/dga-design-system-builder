// dga.css first, so the project's own styles in main.css can build on it.
// Imported (not linked from public/) so Vite bundles the fonts with hashed names.
import './assets/dga/css/dga.css'
import './assets/main.css'

import { createApp } from 'vue'
import App from './App.vue'

createApp(App).mount('#app')
