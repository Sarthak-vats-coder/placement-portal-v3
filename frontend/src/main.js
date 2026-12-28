import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import '@fontsource/host-grotesk/latin-400.css'
import '@fontsource/host-grotesk/latin-500.css'
import '@fontsource/host-grotesk/latin-600.css'
import '@fontsource/atkinson-hyperlegible-mono/latin-400.css'
import 'bootstrap/dist/css/bootstrap.min.css'
import "bootstrap-icons/font/bootstrap-icons.css";
import 'bootstrap'
import '../portal.css'

const app = createApp(App)

app.use(router)
app.mount('#app')
