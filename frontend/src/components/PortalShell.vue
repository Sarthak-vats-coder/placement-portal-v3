<template>
  <div class="portal-shell">
    <header class="portal-header">
      <RouterLink to="/" class="brand"><span class="brand-mark"><i class="bi bi-diagram-3" aria-hidden="true"></i></span><span>Placement Portal</span></RouterLink>
      <nav class="header-actions" aria-label="Session actions">
        <span v-if="isDemo" class="demo-label">Demo workspace</span>
        <select v-if="isDemo" aria-label="Switch demo role" class="form-select role-switch" :value="role" :disabled="busy" @change="switchRole($event.target.value)">
          <option value="ADMIN">Administrator</option><option value="STUDENT">Student</option><option value="COMPANY">Recruiter</option>
        </select>
        <button v-if="isDemo" type="button" class="btn btn-outline-secondary btn-sm" :disabled="busy" @click="reset">Reset demo</button>
        <button type="button" class="btn btn-outline-secondary btn-sm text-nowrap" @click="logout"><i class="bi bi-box-arrow-right" aria-hidden="true"></i> {{ isDemo ? 'Exit demo' : 'Sign out' }}</button>
      </nav>
    </header>
    <div v-if="error" role="alert" class="alert alert-danger shell-alert">{{ error }}</div>
    <div class="portal-body">
      <Sidebar :user="user" :items="items" />
      <main class="portal-main" id="main-content"><router-view :key="`${$route.fullPath}-${version}`" /></main>
    </div>
  </div>
</template>
<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import Sidebar from './Sidebar.vue'
import api, { clearAuth, currentRole, enterDemo, resetDemo, demoSession } from '../services/api'
const props = defineProps({ items: { type: Array, required: true } })
const router = useRouter()
const user = ref({ name: '', role: '' })
const role = computed(() => user.value.role || currentRole())
const isDemo = ref(Boolean(demoSession()))
const busy = ref(false)
const version = ref(0)
const error = ref('')
async function loadUser() {
  try { user.value = (await api.get('/auth/me')).data }
  catch (err) { error.value = err.response?.data?.message || 'Unable to load your workspace. Please sign in again.' }
}
onMounted(loadUser)
function logout() { clearAuth(); router.replace('/') }
async function changeSession(action) {
  busy.value = true; error.value = ''
  try {
    const result = await action()
    user.value = { name: '', role: result.role }
    await router.push(`/${result.role.toLowerCase()}/dashboard`)
    version.value++
    await loadUser()
  } catch (err) { error.value = err.response?.data?.message || 'Unable to update demo. Please try again.' }
  finally { busy.value = false }
}
function switchRole(nextRole) { changeSession(() => enterDemo(nextRole)) }
function reset() { if (window.confirm('Reset this demo workspace to its sample data?')) changeSession(() => resetDemo(role.value)) }
</script>
