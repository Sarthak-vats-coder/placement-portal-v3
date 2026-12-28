<template>
  <div>
      <div class="dashboard-page admin-detail">

        <header class="dashboard-heading">
          <div><h1>Application details</h1></div>
          <RouterLink class="btn btn-outline-primary" to="/admin/jobs">Back to jobs</RouterLink>
        </header>
        <p v-if="message" class="alert alert-success" role="status">{{ message }}</p>
        <p v-if="actionError" class="alert alert-danger" role="alert">{{ actionError }}</p>
        <div v-if="loading" class="view-state" role="status">Loading application details.</div>
        <div v-else-if="loadError" class="view-state" role="alert">
          <p>{{ loadError }}</p>
          <button class="btn btn-outline-primary" @click="fetchApplicationDetails">Try again</button>
        </div>
        <div v-else class="admin-record-stack admin-application-dossier">


            <DetailsCard class="dossier-overview" title="Application Details" :fields="applicationFields" >
                <template #offer_letter>
                <span v-if="placement?.offer_letter">
                    <a href="#"  @click.prevent="viewOfferLetter" >View Offer Letter</a>
                </span>
                <span v-else>
                </span>
                </template>
                <template #meeting_link>
                <span v-if="meetingLink">
                    <a :href="meetingLink" target="_blank" rel="noopener noreferrer">Join Meeting</a>
                </span>
                <span v-else>
                </span>
                </template>
            </DetailsCard>

            <DetailsCard class="dossier-wide" title="Job Post " :fields="jobFields" />

            <DetailsCard title="Student " :fields="studentFields" >
            <template #resume>
                <span v-if="student.resume">
                    <a href="#"  @click.prevent="viewResume" >View Resume</a>
                </span>
                <span v-else>
                </span>
            </template>
            </DetailsCard>

            <DetailsCard title="Company" :fields="companyFields"/>




            <DetailsCard v-if="placement" class="dossier-wide" title="Placement " :fields="placementFields" >
                <template #offer_letter>
                <span v-if="placement?.offer_letter">
                    <a href="#"  @click.prevent="viewOfferLetter" >View Offer Letter</a>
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
import "./admin-records.css"

  import {useRoute} from "vue-router";
  import { ref, onMounted, computed } from 'vue';
  import api from '../../services/api';
  import DetailsCard from '../../components/DetailsCard.vue';

  const route = useRoute();
  const loading = ref(true);
  const loadError = ref('');
  const actionError = ref('');
  const message = ref('');

    const jobFields = computed(() =>
    [
        { label: 'Title', value: job_post.value.title, key: 'title' },
        { label: 'Position', value: job_post.value.position, key: 'position' },
        { label: 'Eligibility', value: job_post.value.eligibility, key: 'eligibility' },
        { label: 'Description', value: job_post.value.description, key: 'description', span: 12 },
        { label: 'Location', value: job_post.value.location, key: 'location' },
        { label: 'Salary Range', value: job_post.value.salary_range, key: 'salary_range' },
        { label: 'Benefits', value: job_post.value.benefits, key: 'benefits' },
        { label: 'Deadline', value: job_post.value.deadline, key: 'deadline' },
        { label: 'Status', value: job_post.value.status, key: 'status' }
    ].filter(field => field.value)
    )

    const studentFields = computed(() =>
    [
        { label: 'Name', value: student.value.name, key: 'name' },
        { label: 'Email', value: student.value.email, key: 'email' },
        { label: 'Phone Number', value: student.value.phone_no, key: 'phone_no' },
        { label: 'Department', value: student.value.department, key: 'department' },
        { label: 'CGPA', value: student.value.cgpa, key: 'cgpa' },
        { label: 'Skills', value: student.value.skills , key: 'skills' },
        {label: 'Experience', value: student.value.experience, key: 'experience'},
        { label: 'Resume', value: student.value.resume || 'Not uploaded', key: 'resume' },
        { label: 'Blacklisted', value: student.value.is_blacklisted ? 'Yes' : 'No', key: 'is_blacklisted' }
    ].filter(field => field.value)
    )
    const companyFields = computed(() =>
    [
        { label: 'Name', value: company.value.name, key: 'name' },
        { label: 'Website', value: company.value.website, key: 'website' },
        { label: 'Industry', value: company.value.industry, key: 'industry' },
        { label: 'Description', value: company.value.description, key: 'description', span: 12 },
        { label: 'Email', value: company.value.email, key: 'email' },
        { label: 'Phone Number', value: company.value.phone_no, key: 'phone_no' }
    ].filter(field => field.value)
    )
  const applicationFields = computed(() =>
  [
    { label: 'Application Date', value: application.value.application_date, key: 'application_date' },
    { label: 'Status', value: application.value.status, key: 'status' },
    { label: 'Interview Date', value: application.value.interview_date, key: 'interview_date' },
    { label: 'Interview Time', value: application.value.interview_time, key: 'interview_time' },
    { label: 'Meeting Link', value: application.value.meeting_link, key: 'meeting_link',span: 8 },
    { label: 'Feedback', value: application.value.feedback, key: 'feedback' }
  ].filter(field => field.value)
)

const placementFields = computed(() =>
  [
    { label: 'Position', value: placement.value.position, key: 'position' },
    { label: 'Salary', value: placement.value.salary, key: 'salary' },
    { label: 'Placement Date', value: placement.value.joining_date, key: 'placement_date' },
    { label: 'Placement Status', value: placement.value.offer_letter, key: 'offer_letter' }
  ].filter(field => field.value))


const application = ref({});
const meetingLink = computed(() => {
  try {
    const url = new URL(application.value.meeting_link);
    return ['http:', 'https:'].includes(url.protocol) ? url.href : '';
  } catch { return ''; }
});
const company = ref({});
const student = ref({});
const placement = ref({});
const job_post = ref({});
  async function fetchApplicationDetails() {
    loading.value = true;
    loadError.value = "";
    try {
      const Response = await api.get(`/admin/application/${route.params.id}`);
        application.value = Response.data.application;
        company.value = Response.data.company;
        student.value = Response.data.student;
        job_post.value = Response.data.job_post;
        placement.value = Response.data.placement;
    }
    catch (error) {loadError.value = error.response?.data?.message || "Unable to load application details.";}
    finally {loading.value = false;}
  };

  async function viewResume() {
    try {
        const response = await api.get(`/admin/resume/${student.value.id}`, {responseType: "blob",});
        const url = URL.createObjectURL(response.data);
        window.open(url, "_blank", "noopener,noreferrer");
        setTimeout(() => URL.revokeObjectURL(url), 60000);
    } catch (err) {
      actionError.value = err.response?.data?.message || "Unable to complete the request.";
    }
  }
  async function viewOfferLetter() {
    try {
        const response = await api.get(`/admin/offer-letter/${placement.value.id}`, {responseType: "blob",});
        const url = URL.createObjectURL(response.data);
        window.open(url, "_blank", "noopener,noreferrer");
        setTimeout(() => URL.revokeObjectURL(url), 60000);
    } catch (err) {
      actionError.value = err.response?.data?.message || "Unable to complete the request.";
    }
  }

onMounted(async () => {await fetchApplicationDetails();});
</script>
