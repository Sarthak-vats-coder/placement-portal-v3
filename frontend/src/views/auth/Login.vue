<template>
  <div class="entry-page">
    <header class="entry-header"><div class="brand"><i class="bi bi-diagram-3" aria-hidden="true"></i><span>Placement Portal</span></div><span class="entry-label">Interactive portfolio project</span></header>
    <main class="entry-content">
      <section class="entry-intro">
        <h1>From application to placement.</h1>
        <p>Explore the campus recruitment process from three perspectives.</p>
        <div v-if="demoEnabled" class="role-options" aria-label="Choose a demo role">
          <button v-for="item in roles" :key="item.role" class="role-option" type="button" :disabled="busy" @click="demo(item.role)">
            <span class="role-icon"><i :class="item.icon" aria-hidden="true"></i></span><span class="role-copy"><strong>{{ item.name }}</strong><span>{{ item.description }}</span></span><i class="bi bi-chevron-right" aria-hidden="true"></i>
          </button>
        </div>
        <p v-if="error" role="alert" class="entry-error">{{ error }}</p>
        <p v-if="busy" class="entry-note" role="status">Preparing your workspace…</p>
        <p v-else-if="demoEnabled" class="entry-note">Sample data. Your own temporary workspace.</p>
      </section>
      <section class="entry-workflow" aria-label="Recruitment workflow">
        <div class="workflow-header"><span>Recruitment workflow</span><i class="bi bi-diagram-3" aria-hidden="true"></i></div>
        <div v-for="(step,index) in steps" :key="step.title" class="workflow-step"><span class="workflow-index">{{ String(index + 1).padStart(2,'0') }}</span><div><h2>{{ step.title }}</h2><p>{{ step.detail }}</p></div><i :class="step.icon" aria-hidden="true"></i></div>
        <div class="workflow-footer"><i class="bi bi-check2-circle" aria-hidden="true"></i><span>A complete recruitment lifecycle</span></div>
      </section>
    </main>
    <footer v-if="!demoOnly" class="entry-footer"><span>Have an account?</span><button class="text-link" type="button" @click="showLogin = !showLogin">{{ showLogin ? 'Hide sign in' : 'Sign in' }}</button><RouterLink to="/register/student">Student registration</RouterLink><RouterLink to="/register/company">Company registration</RouterLink></footer>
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
