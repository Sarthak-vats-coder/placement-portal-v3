<template><PortalShell :items="items" /></template>
<script setup>
import PortalShell from '../components/PortalShell.vue'
const items = [
{label:'Overview', icon:'bi bi-grid', to:'/admin/dashboard'},
{label:'Students', icon:'bi bi-people', to:'/admin/students'},
{label:'Companies', icon:'bi bi-buildings', to:'/admin/companies'},
{label:'Job posts', icon:'bi bi-briefcase', to:'/admin/jobs'},
{label:'Placements',icon:'bi bi-file-earmark-text',to:'/admin/placements'},
{label:'Search',icon:'bi bi-search',to:'/admin/search'}]
</script>
