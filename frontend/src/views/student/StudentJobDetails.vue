<template>
  <div class="dashboard-page">
    <header class="dashboard-heading">
      <div>
        <h1>{{ job.title || 'Job details' }}</h1>
        <p v-if="job.company_name" class="dashboard-intro">{{ job.company_name }} / {{ job.position }}</p>
      </div>
      <RouterLink class="btn btn-outline-primary" to="/student/jobs">Back to available jobs</RouterLink>
    </header>

    <p v-if="message" class="alert alert-success" role="status">{{ message }}</p>
    <p v-if="actionError" class="alert alert-danger" role="alert">{{ actionError }}</p>
    <div v-if="loading" class="view-state" role="status">Loading job details.</div>
    <div v-else-if="loadError" class="view-state" role="alert">
      <p>{{ loadError }}</p>
      <button class="btn btn-outline-primary" @click="load">Try again</button>
    </div>

    <div v-else class="dashboard-grid student-detail-grid">
      <DetailsCard title="About the opportunity" :fields="fields">
        <template #status>
          <span v-if="job.status" class="status-badge" :class="`status-${job.status.toLowerCase()}`">{{ formatStatus(job.status) }}</span>
          <span v-else>Available</span>
        </template>
        <template #offer_letter>
          <button v-if="job.offer_letter" class="btn btn-sm btn-outline-primary" @click="viewOfferLetter">View offer letter</button>
          <span v-else>Not uploaded</span>
        </template>
      </DetailsCard>

      <section class="dashboard-panel apply-panel">
        <header class="section-heading">
          <div>
            <h2>Apply for this role</h2>
            <p>{{ job.has_applied ? 'Your application has been submitted.' : 'Review the requirements before submitting.' }}</p>
          </div>
        </header>
        <template v-if="job.has_applied">
          <p><span class="status-badge" :class="`status-${job.status?.toLowerCase() || 'applied'}`">{{ formatStatus(job.status || 'APPLIED') }}</span></p>
          <RouterLink class="btn btn-outline-primary" to="/student/history">Track application</RouterLink>
        </template>
        <template v-else>
          <button class="btn btn-primary w-100 text-nowrap" :disabled="applying" @click="applyForJob">{{ applying ? 'Submitting.' : 'Submit application' }}</button>
          <p class="mt-3"><RouterLink to="/student/profile">Check your profile and resume</RouterLink></p>
        </template>
      </section>
    </div>
  </div>
</template>

<script setup>
import { useRoute } from 'vue-router'
import { computed, onMounted, ref, watch } from 'vue'
import api from '../../services/api'
import DetailsCard from '../../components/DetailsCard.vue'

const route = useRoute()
const job = ref({})
const loading = ref(true)
const applying = ref(false)
const loadError = ref('')
const actionError = ref('')
const message = ref('')

const formatStatus = status => status.toLowerCase().replaceAll('_', ' ').replace(/^./, char => char.toUpperCase())
const fields = computed(() => [
  { label: 'Job title', value: job.value.title, key: 'title' },
  { label: 'Position', value: job.value.position, key: 'position' },
  { label: 'Description', value: job.value.description, key: 'description', span: 12 },
  { label: 'Eligibility', value: job.value.eligibility, key: 'eligibility', span: 12 },
  { label: 'Required skills', value: job.value.required_skills, key: 'required_skills', span: 12 },
  { label: 'Experience required', value: job.value.experience_required, key: 'experience_required' },
  { label: 'Location', value: job.value.location, key: 'location' },
  { label: 'Salary range', value: job.value.salary_range, key: 'salary_range' },
  { label: 'Deadline', value: formatDate(job.value.deadline), key: 'deadline' },
  { label: 'Benefits', value: job.value.benefits, key: 'benefits', span: 12 },
  { label: 'Company', value: job.value.company_name, key: 'company_name' },
  { label: 'Application status', value: job.value.status, key: 'status' },
  { label: 'Offer letter', value: job.value.offer_letter, key: 'offer_letter' },
])

function formatDate(value) {
  if (!value) return '—'
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? value : new Intl.DateTimeFormat('en-IN', { dateStyle: 'medium' }).format(date)
}

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    job.value = (await api.get(`/student/job/${route.params.id}`)).data.job_post
  } catch (error) {
    loadError.value = error.response?.data?.message || 'Unable to load this job.'
  } finally {
    loading.value = false
  }
}

async function applyForJob() {
  if (applying.value || job.value.has_applied) return
  applying.value = true
  actionError.value = ''
  message.value = ''
  try {
    await api.post(`/student/job/${job.value.job_post_id}/apply`)
    job.value.has_applied = true
    job.value.status = 'APPLIED'
    message.value = 'Application submitted successfully.'
    await load()
  } catch (error) {
    actionError.value = error.response?.data?.message || 'Unable to submit your application.'
  } finally {
    applying.value = false
  }
}

async function viewOfferLetter() {
  actionError.value = ''
  try {
    const response = await api.get(`/student/offer-letter/${job.value.placement_id}`, { responseType: 'blob' })
    const url = URL.createObjectURL(response.data)
    window.open(url, '_blank', 'noopener,noreferrer')
    setTimeout(() => URL.revokeObjectURL(url), 60000)
  } catch {
    actionError.value = 'Unable to open the offer letter.'
  }
}

onMounted(load)
watch(() => route.params.id, id => {
  if (!id) return
  message.value = ''
  actionError.value = ''
  load()
})
</script>

<style scoped>
.student-detail-grid { grid-template-columns:minmax(0,1.7fr) minmax(0,1fr); }
.apply-panel { border-top:2px solid var(--color-accent); }
.apply-panel .section-heading { margin-bottom:var(--space-lg); }
@media(max-width:1000px) { .student-detail-grid { grid-template-columns:1fr; } }
</style>
