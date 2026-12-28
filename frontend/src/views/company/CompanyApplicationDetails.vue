<template>
  <div class="dashboard-page">
    <header class="dashboard-heading">
      <div>
        <h1>{{ application.student_name || 'Candidate details' }}</h1>
        <p class="dashboard-intro">Review this application and advance the candidate through recruitment.</p>
      </div>
      <RouterLink class="btn btn-outline-primary" to="/company/history">Back to candidates</RouterLink>
    </header>
    <p v-if="message" class="alert alert-success" role="status">{{ message }}</p>
    <p v-if="actionError" class="alert alert-danger" role="alert">{{ actionError }}</p>

    <div v-if="loading" class="view-state" role="status">Loading candidate.</div>
    <div v-else-if="loadError" class="view-state" role="alert">
      <p>{{ loadError }}</p>
      <button class="btn btn-outline-primary" @click="load">Try again</button>
    </div>

    <div v-else class="candidate-workspace">
      <DetailsCard title="Application details" :fields="fields">
        <template #status>
          <span class="status-badge" :class="`status-${application.status?.toLowerCase()}`">{{ formatStatus(application.status) }}</span>
        </template>
        <template #student_resume>
          <button v-if="application.student_resume" class="btn btn-sm btn-outline-primary" @click="viewResume">View resume</button>
          <span v-else>Not uploaded</span>
        </template>
        <template #offer_letter>
          <button v-if="application.offer_letter" class="btn btn-sm btn-outline-primary" @click="viewOfferLetter">View offer letter</button>
          <span v-else>Not uploaded</span>
        </template>
        <template #meeting_link>
          <a v-if="meetingLink" :href="meetingLink" target="_blank" rel="noopener noreferrer">Join interview</a>
          <span v-else>Not scheduled</span>
        </template>
      </DetailsCard>

      <section class="candidate-stage-panel dashboard-panel">
        <header class="section-heading">
          <div>
            <h2>Recruitment stage</h2>
            <p>Current status {{ formatStatus(application.status) }}</p>
          </div>
        </header>
        <ol class="candidate-trail">
          <li v-for="stage in stageLabels" :key="stage.key" class="candidate-trail-step" :class="{ 'is-current': stage.key === application.status }">
            <div class="candidate-trail-label">
              <span class="candidate-stage-name">{{ stage.label }}</span>
              <span v-if="stage.key === application.status" class="status-badge status-active">Current</span>
            </div>
          </li>
        </ol>
        <p v-if="application.status === 'REJECTED'" class="status-badge status-rejected">Application closed</p>
        <div v-if="actions.length" class="candidate-actions">
          <button v-for="action in actions" :key="action.key" class="btn" :class="action.key === 'REJECTED' ? 'btn-outline-danger' : 'btn-primary'" :disabled="saving" @click="openStatusForm(action.key)">
            {{ action.label }}
          </button>
        </div>
        <p v-else class="mt-3">No further recruitment actions.</p>
      </section>

      <section v-if="pendingStatus" class="candidate-update dashboard-section" ref="formSection" tabindex="-1">
        <BaseForm
          :title="formTitle"
          :fields="formFields"
          :model="form"
          button-text="Confirm update"
          :busy="saving"
          :error="formError"
          @submit="submitStatus"
        />
        <button class="btn btn-outline-primary mt-3" :disabled="saving" @click="pendingStatus = ''">Cancel</button>
      </section>
    </div>
  </div>
</template>

<script setup>
import { computed, nextTick, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import api from '../../services/api'
import DetailsCard from '../../components/DetailsCard.vue'
import BaseForm from '../../components/BaseForm.vue'

const route = useRoute()
const loading = ref(true)
const loadError = ref('')
const actionError = ref('')
const message = ref('')
const saving = ref(false)
const application = ref({})
const pendingStatus = ref('')
const formError = ref('')
const form = ref({})
const offerLetterFile = ref(null)
const formSection = ref(null)

const stageLabels = [
  { key: 'APPLIED', label: 'Applied' },
  { key: 'SHORTLISTED', label: 'Shortlisted' },
  { key: 'INTERVIEW_SCHEDULED', label: 'Interview scheduled' },
  { key: 'SELECTED', label: 'Selected' },
  { key: 'PLACED', label: 'Placed' },
]
const formatStatus = status => status ? status.toLowerCase().replaceAll('_', ' ').replace(/^./, char => char.toUpperCase()) : '—'

const fields = computed(() => [
  { label: 'Name', value: application.value.student_name, key: 'student_name' },
  { label: 'Email', value: application.value.student_email, key: 'student_email' },
  { label: 'Phone', value: application.value.student_phone, key: 'student_phone' },
  { label: 'Resume', value: application.value.student_resume, key: 'student_resume' },
  { label: 'Skills', value: application.value.student_skills, key: 'student_skills', span: 12 },
  { label: 'Experience', value: application.value.student_experience, key: 'student_experience', span: 12 },
  { label: 'Application date', value: formatDate(application.value.application_date), key: 'application_date' },
  { label: 'Status', value: application.value.status, key: 'status' },
  { label: 'Offer letter', value: application.value.offer_letter, key: 'offer_letter' },
  { label: 'Interview date', value: formatDate(application.value.interview_date), key: 'interview_date' },
  { label: 'Interview time', value: application.value.interview_time, key: 'interview_time' },
  { label: 'Meeting link', value: application.value.meeting_link, key: 'meeting_link' },
  { label: 'Feedback', value: application.value.feedback, key: 'feedback', span: 12 },
])

const actions = computed(() => {
  switch (application.value.status) {
    case 'APPLIED':
      return [{ key: 'SHORTLISTED', label: 'Shortlist' }, { key: 'REJECTED', label: 'Reject' }]
    case 'SHORTLISTED':
      return [{ key: 'INTERVIEW_SCHEDULED', label: 'Schedule interview' }, { key: 'REJECTED', label: 'Reject' }]
    case 'INTERVIEW_SCHEDULED':
      return [{ key: 'SELECTED', label: 'Select candidate' }, { key: 'REJECTED', label: 'Reject' }]
    case 'SELECTED':
      return [{ key: 'PLACED', label: 'Confirm placement' }]
    default:
      return []
  }
})

const titles = {
  SHORTLISTED: 'Shortlist candidate',
  REJECTED: 'Reject candidate',
  INTERVIEW_SCHEDULED: 'Schedule interview',
  SELECTED: 'Select candidate',
  PLACED: 'Confirm placement',
}
const formTitle = computed(() => titles[pendingStatus.value] || 'Update application')
const meetingLink = computed(() => {
  try {
    const url = new URL(application.value.meeting_link)
    return ['https:', 'http:'].includes(url.protocol) ? url.href : ''
  } catch {
    return ''
  }
})

function formatDate(value) {
  if (!value) return '—'
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? value : new Intl.DateTimeFormat('en-IN', { dateStyle: 'medium' }).format(date)
}

const formFields = computed(() => {
  const now = new Date()
  const today = new Date(now.getTime() - now.getTimezoneOffset() * 60000).toISOString().slice(0, 10)
  if (pendingStatus.value === 'SHORTLISTED' || pendingStatus.value === 'REJECTED' || pendingStatus.value === 'SELECTED') {
    return [{ key: 'feedback', label: 'Feedback', component: 'textarea', required: pendingStatus.value !== 'SELECTED' }]
  }
  if (pendingStatus.value === 'INTERVIEW_SCHEDULED') {
    return [
      { key: 'interview_date', label: 'Date', type: 'date', min: today, required: true },
      { key: 'interview_time', label: 'Time', type: 'time', required: true },
      { key: 'meeting_link', label: 'Meeting URL', type: 'url', placeholder: 'https://example.com/meeting', required: true },
    ]
  }
  return [
    { key: 'joining_date', label: 'Joining date', type: 'date', min: today, required: true },
    { key: 'offer_letter', label: 'Offer letter', type: 'file', accept: '.pdf,.doc,.docx', required: true, onChange: handleOfferLetterSelect },
  ]
})

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    application.value = (await api.get(`/company/job/application/${route.params.id}`)).data.application
  } catch (error) {
    loadError.value = error.response?.data?.message || 'Unable to load the candidate.'
  } finally {
    loading.value = false
  }
}

async function openDocument(path, name) {
  actionError.value = ''
  try {
    const response = await api.get(path, { responseType: 'blob' })
    const url = URL.createObjectURL(response.data)
    window.open(url, '_blank', 'noopener,noreferrer')
    setTimeout(() => URL.revokeObjectURL(url), 60000)
  } catch {
    actionError.value = `Unable to open the ${name}.`
  }
}

function viewResume() {
  return openDocument(`/company/resume/${application.value.student_id}`, 'resume')
}

function viewOfferLetter() {
  return openDocument(`/company/offer-letter/${application.value.placement_id}`, 'offer letter')
}

async function openStatusForm(status) {
  pendingStatus.value = status
  form.value = { feedback: '', interview_date: '', interview_time: '', meeting_link: '', joining_date: '' }
  offerLetterFile.value = null
  formError.value = ''
  await nextTick()
  formSection.value?.focus()
}

function handleOfferLetterSelect(event) {
  offerLetterFile.value = event.target.files?.[0] || null
}

async function submitStatus() {
  if (saving.value || !pendingStatus.value) return
  if (pendingStatus.value === 'PLACED' && !offerLetterFile.value) {
    formError.value = 'Select an offer letter to confirm placement.'
    return
  }
  saving.value = true
  formError.value = ''
  message.value = ''
  const data = new FormData()
  data.append('status', pendingStatus.value)
  for (const field of formFields.value) {
    if (field.key !== 'offer_letter') data.append(field.key, form.value[field.key] || '')
  }
  if (pendingStatus.value === 'PLACED') data.append('offer_letter', offerLetterFile.value)

  try {
    await api.put(`/company/job/application/${route.params.id}`, data)
    pendingStatus.value = ''
    message.value = 'Application updated successfully.'
    await load()
  } catch (error) {
    formError.value = error.response?.data?.message || 'Unable to update the application.'
  } finally {
    saving.value = false
  }
}

onMounted(load)
watch(() => route.params.id, id => {
  if (!id) return
  pendingStatus.value = ''
  actionError.value = ''
  message.value = ''
  load()
})
</script>
<style scoped>
h1 { overflow-wrap: break-word; min-width: 0; text-wrap: balance; }
.candidate-workspace { display: grid; grid-template-columns: minmax(0, 1.6fr) minmax(0, 1fr); align-items: start; gap: var(--space-lg); }
.candidate-stage-panel { align-self: start; }
.candidate-trail { list-style: none; margin: 0; padding: 0; border-left: var(--rule-hair) solid var(--color-rule-2); }
.candidate-trail-step { padding: var(--space-sm) var(--space-md); border-bottom: var(--rule-hair) solid var(--color-rule); color: var(--color-muted); }
.candidate-trail-step:last-child { border-bottom: 0; }
.candidate-trail-step.is-current { background: var(--color-accent-soft); color: var(--color-ink); border-left: 2px solid var(--color-accent); }
.candidate-trail-label { display: flex; align-items: center; justify-content: space-between; gap: var(--space-xs); }
.candidate-stage-name { font-size: var(--text-sm); }
.candidate-actions { display: flex; flex-wrap: wrap; gap: var(--space-xs); border-top: var(--rule-hair) solid var(--color-rule); padding-top: var(--space-lg); margin-top: var(--space-lg); }
.candidate-update { grid-column: 1/-1; }
@media(max-width: 900px) { .candidate-workspace { grid-template-columns: minmax(0, 1fr); } .candidate-stage-panel { grid-row: 1; } }

</style>
