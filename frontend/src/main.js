import { createApp } from 'vue'
import { createPinia } from 'pinia'

import App from './App.vue'
import router from './router'
import GoogleSignInPlugin from 'vue3-google-login'


const app = createApp(App)

app.use(createPinia())
app.use(router)
app.use(GoogleSignInPlugin, {
    clientId: '1093834749728-tbrmecdc1i9380bgf8a7ci90lbqchv67.apps.googleusercontent.com',
})
app.mount('#app')
