<template>
  <div>
      <div class="dashboard-page">

        <header class="dashboard-heading">
          <div><h1>Application details</h1></div>
          <RouterLink class="btn btn-outline-primary" to="/student/history">Back to applications</RouterLink>
        </header>
        <p v-if="message" class="alert alert-success" role="status">{{ message }}</p>
        <p v-if="actionError" class="alert alert-danger" role="alert">{{ actionError }}</p>
        <div v-if="loading" class="view-state" role="status">Loading application details.</div>
        <div v-else-if="loadError" class="view-state" role="alert">
          <p>{{ loadError }}</p>
          <button class="btn btn-outline-primary" @click="fetchApplicationDetails">Try again</button>
        </div>
        <div v-else class="application-record">
          <header class="application-record-heading"><div><p>{{ application.company_name }}</p><h2>{{ application.job_title }}</h2><span>{{ application.job_position }}</span></div><span v-if="application.status" class="status-badge" :class="`status-${application.status.toLowerCase()}`">{{ formatStatus(application.status) }}</span></header>
<DetailsCard title="Application Details" :fields="fields" >
<template #status><span v-if="application.status" class="status-badge" :class="`status-${application.status.toLowerCase()}`">{{ formatStatus(application.status) }}</span></template>
            <template #offer_letter>
              <span v-if="application.offer_letter">
                <a href="#"  @click.prevent="viewOfferLetter" class="btn btn-outline-primary btn-sm">View Offer Letter</a>
              </span>
              <span v-else>
              </span>
            </template>
            <template #meeting_link>
              <span v-if="meetingLink">
                <a :href="meetingLink" target="_blank" rel="noopener noreferrer" class="btn btn-primary btn-sm">Join Meeting</a>
              </span>
              <span v-else>
              </span>
            </template>
          </DetailsCard>
        </div>
        
      </div>
  </div>
</template>

<script setup>

  import {useRoute} from "vue-router";
  import { ref, onMounted, computed } from 'vue';
  import api from '../../services/api';
  import DetailsCard from '../../components/DetailsCard.vue';

  const route = useRoute();
  const loading = ref(true);
  const loadError = ref('');
  const actionError = ref('');
  const message = ref('');

  const fields = computed(() =>
    [
      { label: 'Company Name', value: application.value.company_name, key: 'company_name' },
      { label: 'Company Email', value: application.value.company_email, key: 'company_email' },
      { label: 'Job Title', value: application.value.job_title, key: 'job_title' },
      { label: 'Job Position', value: application.value.job_position, key: 'job_position' },
      { label: 'Salary Range', value: application.value.salary_range, key: 'salary_range' },
      { label: 'Student Resume', value: application.value.student_resume, key: 'student_resume' },
      { label: 'Offer Letter', value: application.value.offer_letter, key: 'offer_letter' },
      { label: 'Application Date', value: application.value.application_date, key: 'application_date' },
      { label: 'Status', value: application.value.status, key: 'status' },
      { label: 'Interview Date', value: application.value.interview_date, key: 'interview_date' },
      { label: 'Interview Time', value: application.value.interview_time, key: 'interview_time' },
      { label: 'Meeting Link', value: application.value.meeting_link, key: 'meeting_link',span: 8 },
      { label: 'Feedback', value: application.value.feedback, key: 'feedback' }
    ].filter(field => field.value)
  )

  const application = ref({});
  const formatStatus = status => status.toLowerCase().replaceAll("_", " ").replace(/^./, char => char.toUpperCase());
  const meetingLink = computed(() => {
    try {
      const url = new URL(application.value.meeting_link);
      return ['http:', 'https:'].includes(url.protocol) ? url.href : '';
    } catch { return ''; }
  });
  async function fetchApplicationDetails() {
    loading.value = true;
    loadError.value = "";
    try {
      const Response = await api.get(`/student/application/${route.params.id}`);
        application.value = Response.data.application;
    }
    catch (error) {loadError.value = error.response?.data?.message || "Unable to load application details.";} 
    finally {loading.value = false;}
  };

  async function viewOfferLetter() {
    try {
        const response = await api.get(`/student/offer-letter/${application.value.placement_id}`, {responseType: "blob",});
        const url = URL.createObjectURL(response.data);
        window.open(url, "_blank", "noopener,noreferrer");
        setTimeout(() => URL.revokeObjectURL(url), 60000);
    } catch (err) {
      actionError.value = err.response?.data?.message || "Unable to complete the request.";
    }
  }
  
  onMounted(async () => {await fetchApplicationDetails();});
</script>
<style scoped>
.application-record { display:grid; gap:var(--space-lg); }
.application-record-heading { display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:var(--space-md); border-block:1px solid var(--color-rule); border-inline-start:2px solid var(--color-accent); padding:var(--space-lg); background:var(--color-paper-2); }
.application-record-heading div { min-width:0; }
.application-record-heading p { color:var(--color-muted); font-size:var(--text-sm); margin:0 0 var(--space-xs); }
.application-record-heading h2 { font-size:clamp(1.35rem,2.5vw,2.25rem); font-weight:500; color:var(--color-ink); margin:0 0 var(--space-xs); overflow-wrap:break-word; min-width:0; text-wrap:balance; }
.application-record-heading span { color:var(--color-ink-2); }
</style>
