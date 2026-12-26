<template><PortalShell :items="items" /></template>
<script setup>
import PortalShell from '../components/PortalShell.vue'
const items = [
{label:'Overview',icon:'bi bi-grid',to:'/company/dashboard'},
{label:'Create job',icon:'bi bi-briefcase',to:'/company/job/create'},
{label:'Hiring history',icon:'bi bi-clock-history',to:'/company/history'}]
</script>
