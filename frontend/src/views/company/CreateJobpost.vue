<template>
  <div class="dashboard-page">
    <header class="dashboard-heading">
      <div>
        <h1>Create job post</h1>
        <p class="dashboard-intro">Publish a new campus recruitment opportunity for admin approval.</p>
      </div>
      <RouterLink class="btn btn-outline-primary" to="/company/dashboard">Back to recruitment</RouterLink>
    </header>
    <BaseForm
      class="job-create-form"
      title="Job information"
      subtitle="Complete the role and eligibility details."
      :fields="fields"
      :model="job"
      :busy="saving"
      :error="error"
      button-text="Submit for approval"
      @submit="createJobPost"
    />
  </div>
</template>

<script setup>
import BaseForm from '../../components/BaseForm.vue'
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '../../services/api'

const router = useRouter()
const saving = ref(false)
const error = ref('')
const job = reactive({
  title: '', description: '', position: '', eligibility: '', required_skills: '',
  experience_required: '', benefits: '', location: '', salary_range: '', deadline: '',
})
const today = new Date()
const localDate = new Date(today.getTime() - today.getTimezoneOffset() * 60000).toISOString().slice(0, 10)
const fields = [
  { key: 'title', label: 'Job title', placeholder: 'Software engineer', required: true },
  { key: 'position', label: 'Position', placeholder: 'Graduate trainee', required: true },
  { key: 'description', label: 'Job description', component: 'textarea', rows: 4, required: true },
  { key: 'eligibility', label: 'Eligibility criteria', component: 'textarea', rows: 3, required: true },
  { key: 'required_skills', label: 'Required skills', component: 'textarea', rows: 3, required: true },
  { key: 'experience_required', label: 'Experience required', placeholder: '0–1 years', required: true },
  { key: 'benefits', label: 'Benefits', component: 'textarea', rows: 2, required: true },
  { key: 'location', label: 'Location', placeholder: 'City or remote', required: true },
  { key: 'salary_range', label: 'Salary range', placeholder: '₹6–9 LPA', required: true },
  { key: 'deadline', label: 'Application deadline', type: 'date', min: localDate, required: true },
]

async function createJobPost() {
  if (saving.value) return
  saving.value = true
  error.value = ''
  try {
    await api.post('/company/job/create', job)
    await router.push('/company/dashboard')
  } catch (err) {
    error.value = err.response?.data?.message || 'Unable to create the job post.'
  } finally {
    saving.value = false
  }
}
</script>

<style scoped>
.job-create-form { max-width: 960px; }
.job-create-form :deep(form) { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: var(--space-md) var(--space-lg); }
.job-create-form :deep(.form-field) { margin-bottom: 0; }
.job-create-form :deep(.form-field:has(textarea)), .job-create-form :deep(form > .alert), .job-create-form :deep(form > button), .job-create-form :deep(.form-footer) { grid-column: 1/-1; }
@media(max-width: 680px) { .job-create-form :deep(form) { grid-template-columns: minmax(0, 1fr); } }
</style>
