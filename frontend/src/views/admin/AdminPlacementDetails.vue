<template>
    <div class="dashboard-page admin-detail">

    <header class="dashboard-heading">
          <div><h1>Placement details</h1></div>
          <RouterLink class="btn btn-outline-primary" to="/admin/placements">Back to placements</RouterLink>
        </header>
        <p v-if="message" class="alert alert-success" role="status">{{ message }}</p>
        <p v-if="actionError" class="alert alert-danger" role="alert">{{ actionError }}</p>
        <div v-if="loading" class="view-state" role="status">Loading placement details.</div>
        <div v-else-if="loadError" class="view-state" role="alert">
          <p>{{ loadError }}</p>
          <button class="btn btn-outline-primary" @click="load">Try again</button>
        </div>
        <div v-else class="admin-record-stack">
      <DetailsCard title="Placement Details" :fields="fields" :actions="actions">
        <template #resume>
          <span v-if="placement.resume!== null">
            <a href="#"  @click.prevent="viewResume" >View Resume</a>
          </span>
          <span v-else>
            Not Uploaded
          </span>
        </template>
        <template #offer_letter>
          <span v-if="placement.offer_letter!== null">
            <a href="#"  @click.prevent="viewOfferLetter" >View Offer Letter</a>
          </span>
          <span v-else>
            not Uploaded
          </span>
        </template>
        </DetailsCard>
    </div>

  </div>
  
</template>

<script setup>
import "./admin-records.css"

  import {useRoute, useRouter} from "vue-router";
  import { ref, onMounted, computed } from 'vue';
  import api from '../../services/api';
  import DetailsCard from '../../components/DetailsCard.vue';

  const route = useRoute();
  const router = useRouter();
  const fields = computed(() => [
    {label: "Student Name", value: placement.value.student_name,key: "student_name"},
    {label: "Company Name", value: placement.value.company_name,key: "company_name"},
    {label: "Position", value: placement.value.position,key: "position"},
    {label: "Salary", value: placement.value.salary,key: "salary"},
    {label: "Joining Date", value: placement.value.joining_date,key: "joining_date"},
    {label: "Resume", value: placement.value.resume, isLink: true, key: "resume"},
    {label: "Offer Letter", value: placement.value.offer_letter, isLink: true, key: "offer_letter"},
  ]);

  const actions = computed(() => [
    {label: " Company details",onClick: () => viewCompany(placement.value.company_id)},
    {label: " Job Posts details",onClick: () => viewJob(placement.value.job_post_id)},
    {label: " Student details",onClick: () => viewStudent(placement.value.student_id)},
  ]);
    

  const company = ref({});
  const loading = ref(true);
  const loadError = ref('');
  const actionError = ref('');
  const message = ref('');
    const placement = ref({});
    const viewJob = () => {router.push(`/admin/job/${placement.value.job_post_id}`);};
    const viewCompany = () => {router.push(`/admin/company/${placement.value.company_id}`);};
    const viewStudent = () => {router.push(`/admin/students/${placement.value.student_id}`);};

  async function load() {
    loading.value = true;
    loadError.value = "";
    try {
      const Response = await api.get(`/admin/placement/${route.params.id}`);
        placement.value = Response.data.placement;
      } 
    catch (error) {loadError.value = error.response?.data?.message || "Unable to load placement details.";} 
    finally {loading.value = false;}
  }
onMounted(load);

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

     async function viewResume() {
    try {
        const response = await api.get(`/admin/resume/${placement.value.student_id}`, {responseType: "blob",});
        const url = URL.createObjectURL(response.data);
        window.open(url, "_blank", "noopener,noreferrer");
        setTimeout(() => URL.revokeObjectURL(url), 60000);
    } catch (err) {
      actionError.value = err.response?.data?.message || "Unable to complete the request.";
    }
  }



</script>