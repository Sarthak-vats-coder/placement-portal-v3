<template>
  <div class="entry-page">
    <header class="entry-header">
      <div class="brand"><span class="brand-mark"><i class="bi bi-diagram-3" aria-hidden="true"></i></span><span>Placement Portal</span></div>
      <span class="entry-label">Interactive portfolio project</span>
    </header>
    <main class="entry-content">
      <div class="entry-stage">
        <section class="entry-intro">
          <h1>From application<br>to placement.</h1>
          <p>Explore the campus recruitment process from three perspectives.</p>
          <p v-if="busy" class="entry-note" role="status">Preparing your workspace…</p>
          <p v-else-if="demoEnabled" class="entry-note"><i class="bi bi-shield-check" aria-hidden="true"></i> Sample data. Your own temporary workspace.</p>
          <p v-if="error" role="alert" class="entry-error">{{ error }}</p>
        </section>
        <section v-if="demoEnabled" class="role-selector" aria-label="Choose a demo role">
          <header class="selector-heading"><h2>Choose a demo role</h2><i class="bi bi-person-badge" aria-hidden="true"></i></header>
          <div class="role-options">
            <button v-for="item in roles" :key="item.role" class="role-option" type="button" :disabled="busy" @click="demo(item.role)">
              <span class="role-icon"><i :class="item.icon" aria-hidden="true"></i></span>
              <span class="role-copy"><strong>{{ item.name }}</strong><span>{{ item.description }}</span></span>
              <span class="role-launch"><i class="bi bi-arrow-up-right" aria-hidden="true"></i></span>
            </button>
          </div>
        </section>
      </div>
      <section class="entry-workflow" aria-label="Recruitment workflow">
        <header class="workflow-header"><h2>Recruitment workflow</h2><span><i class="bi bi-check2-circle" aria-hidden="true"></i> A complete recruitment lifecycle</span></header>
        <ol class="workflow-grid">
          <li v-for="(step,index) in steps" :key="step.title" class="workflow-step">
            <div class="workflow-index"><span>{{ String(index + 1).padStart(2,'0') }}</span><i :class="step.icon" aria-hidden="true"></i></div>
            <div class="workflow-copy"><h3>{{ step.title }}</h3><p>{{ step.detail }}</p></div>
          </li>
        </ol>
      </section>
    </main>
    <footer v-if="!demoOnly" class="entry-footer">
      <span>Have an account?</span>
      <button class="text-link text-nowrap" type="button" @click="showLogin = !showLogin">{{ showLogin ? 'Hide sign in' : 'Sign in' }}</button>
      <RouterLink to="/register/student">Student registration</RouterLink>
      <RouterLink to="/register/company">Company registration</RouterLink>
    </footer>
    <section v-if="showLogin" class="entry-signin" aria-label="Sign in"><BaseForm title="Sign in" subtitle="Use your existing portal account." :fields="fields" :model="loginData" :busy="busy" :error="loginError" button-text="Sign in" @submit="login" /></section>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import api, { enterDemo, saveAuth } from '../../services/api'
import BaseForm from '../../components/BaseForm.vue'
const router = useRouter()
const busy = ref(false), error = ref(''), loginError = ref(''), showLogin = ref(false)
const demoOnly = ref(true), demoEnabled = ref(true)
onMounted(async () => {
  try { const {data}=await api.get('/demo/status'); demoOnly.value=data.demo_only; demoEnabled.value=data.enabled; if(!data.enabled) showLogin.value=true }
  catch { demoOnly.value=false }
})
const roles = [
  {role:'ADMIN', name:'Administrator', description:'Review approvals and placements', icon:'bi bi-grid-1x2'},
  {role:'STUDENT', name:'Student', description:'Find jobs and track applications', icon:'bi bi-mortarboard'},
  {role:'COMPANY', name:'Recruiter', description:'Manage jobs and candidates', icon:'bi bi-briefcase'}
]
const steps = [
  {title:'Discover',detail:'Browse open campus opportunities',icon:'bi bi-search'},
  {title:'Apply',detail:'Submit a profile and resume',icon:'bi bi-file-earmark-text'},
  {title:'Interview',detail:'Shortlist and schedule interviews',icon:'bi bi-calendar-event'},
  {title:'Placement',detail:'Confirm an offer and joining date',icon:'bi bi-check2-circle'}
]
const loginData = reactive({email:'', password:''})
const fields = [{key:'email',label:'Email',type:'text',autocomplete:'username',required:true},{key:'password',label:'Password',type:'password',autocomplete:'current-password',required:true}]
function redirect(role) { router.push(`/${role.toLowerCase()}/dashboard`) }
async function demo(role) {
  busy.value = true; error.value = ''
  try { redirect((await enterDemo(role)).role) }
  catch (err) { error.value = err.response?.data?.message || 'The demo could not start. Please try again.' }
  finally { busy.value = false }
}
async function login() {
  busy.value = true; loginError.value = ''
  try { const {data} = await api.post('/auth/login', loginData); saveAuth(data); redirect(data.role) }
  catch (err) { loginError.value = err.response?.data?.message || 'Unable to sign in. Please try again.' }
  finally { busy.value = false }
}
</script>
