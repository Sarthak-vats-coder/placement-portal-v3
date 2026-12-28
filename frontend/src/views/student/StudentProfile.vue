<template>
  <div class="dashboard-page">
    <header class="dashboard-heading">
      <div>
        <h1>Your profile</h1>
        <p class="dashboard-intro">Keep your academic details and resume ready for recruiters.</p>
      </div>
      <RouterLink class="btn btn-outline-primary" to="/student/dashboard">Back to overview</RouterLink>
    </header>
    <p v-if="message" class="alert alert-success" role="status">{{ message }}</p>
    <p v-if="actionError" class="alert alert-danger" role="alert">{{ actionError }}</p>
    <div v-if="loading" class="view-state" role="status">Loading profile.</div>
    <div v-else-if="loadError" class="view-state" role="alert">
      <p>{{ loadError }}</p>
      <button class="btn btn-outline-primary" @click="load">Try again</button>
    </div>
    <div v-else class="dashboard-grid student-profile-grid">
      <DetailsCard v-if="!editMode" title="Profile information" :fields="fields" :actions="actions" />
      <div v-else>
        <BaseForm
          title="Edit profile"
          subtitle="Update your profile information."
          :fields="formFields"
          :model="draft"
          :busy="saving"
          :error="formError"
          button-text="Save changes"
          @submit="updateProfile"
        />
        <button class="btn btn-outline-primary mt-3" :disabled="saving" @click="editMode = false">Cancel</button>
      </div>
      <section class="dashboard-panel resume-panel">
        <header class="section-heading">
          <div>
            <h2>Your resume</h2>
            <p>{{ student.resume ? 'Resume on file' : 'Upload a resume to apply for jobs.' }}</p>
          </div>
        </header>

        <button v-if="student.resume" class="btn btn-outline-primary mb-3 resume-document" @click="viewResume"><i class="bi bi-file-earmark-text" aria-hidden="true"></i> View current resume</button>
        <label for="profile-resume">Upload a PDF, DOC or DOCX file</label>
        <input id="profile-resume" type="file" class="form-control mt-2" accept=".pdf,.doc,.docx" @change="handleResumeSelect">
        <button class="btn btn-primary w-100 mt-3 text-nowrap" :disabled="!resumeFile || uploading" @click="uploadResume">
          {{ uploading ? 'Uploading.' : 'Upload resume' }}
        </button>
      </section>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import api from '../../services/api'
import BaseForm from '../../components/BaseForm.vue'
import DetailsCard from '../../components/DetailsCard.vue'

const student = ref({})
const draft = ref({})
const loading = ref(true)
const loadError = ref('')
const message = ref('')
const actionError = ref('')
const formError = ref('')
const editMode = ref(false)
const saving = ref(false)
const uploading = ref(false)
const resumeFile = ref(null)
const resumeInput = ref(null)

const fields = computed(() => [
  { key: 'name', label: 'Name', value: student.value.name },
  { key: 'email', label: 'Email', value: student.value.email },
  { key: 'phone_no', label: 'Phone number', value: student.value.phone_no },
  { key: 'department', label: 'Department', value: student.value.department },
  { key: 'cgpa', label: 'CGPA', value: student.value.cgpa },
  { key: 'skills', label: 'Skills', value: student.value.skills, span: 12 },
  { key: 'experience', label: 'Experience', value: student.value.experience, span: 12 },
])

const formFields = [
  { key: 'name', label: 'Full name', required: true },
  { key: 'phone_no', label: 'Phone number', type: 'tel', required: true },
  { key: 'department', label: 'Department' },
  { key: 'cgpa', label: 'CGPA', type: 'number', min: 0, max: 10, step: 0.01 },
  { key: 'skills', label: 'Skills', component: 'textarea' },
  { key: 'experience', label: 'Experience', component: 'textarea' },
]
const actions = [{ label: 'Edit profile', onClick: startEditing }]

function startEditing() {
  draft.value = Object.fromEntries(formFields.map(field => [field.key, student.value[field.key] ?? '']))
  formError.value = ''
  editMode.value = true
}

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    student.value = (await api.get('/student/profile')).data.student
  } catch {
    loadError.value = 'Unable to load your profile.'
  } finally {
    loading.value = false
  }
}

function handleResumeSelect(event) {
  resumeInput.value = event.target
  resumeFile.value = event.target.files?.[0] || null
}

async function uploadResume() {
  if (!resumeFile.value || uploading.value) return
  uploading.value = true
  actionError.value = ''
  message.value = ''
  const form = new FormData()
  form.append('resume', resumeFile.value)

  try {
    await api.post('/student/resume', form)
    message.value = 'Resume uploaded successfully.'
    resumeFile.value = null
    if (resumeInput.value) resumeInput.value.value = ''
    await load()
  } catch (error) {
    actionError.value = error.response?.data?.message || 'Unable to upload your resume.'
  } finally {
    uploading.value = false
  }
}

async function viewResume() {
  actionError.value = ''
  try {
    const response = await api.get('/student/resume', { responseType: 'blob' })
    const url = URL.createObjectURL(response.data)
    window.open(url, '_blank', 'noopener,noreferrer')
    setTimeout(() => URL.revokeObjectURL(url), 60000)
  } catch {
    actionError.value = 'Unable to open your resume.'
  }
}

async function updateProfile() {
  if (saving.value) return
  saving.value = true
  formError.value = ''
  message.value = ''
  try {
    const profile = { ...draft.value, cgpa: draft.value.cgpa === '' || draft.value.cgpa === null ? null : Number(draft.value.cgpa) }
    await api.put('/student/profile', profile)
    editMode.value = false
    message.value = 'Profile updated successfully.'
    await load()
  } catch (error) {
    formError.value = error.response?.data?.message || 'Unable to update profile.'
  } finally {
    saving.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.student-profile-grid { grid-template-columns:minmax(0,1.65fr) minmax(0,1fr); }
.resume-panel { border-top:2px solid var(--color-accent); }
.resume-panel .section-heading { align-items:flex-start; }
.resume-document { display:flex; gap:var(--space-xs); align-items:center; text-align:left; white-space:normal; }
.resume-document i { color:var(--color-cool); }
.resume-panel label { color:var(--color-ink-2); font-size:var(--text-sm); }
@media(max-width:1000px) { .student-profile-grid { grid-template-columns:1fr; } }
</style>
