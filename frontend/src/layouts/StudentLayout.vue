<template><PortalShell :items="items" /></template>
<script setup>
import PortalShell from '../components/PortalShell.vue'
const items = [
{label:'Overview',icon:'bi bi-grid',to:'/student/dashboard'},
{label:'Available jobs',icon:'bi bi-briefcase',to:'/student/jobs'},
{label:'Search',icon:'bi bi-search',to:'/student/search'},
{label:'Profile',icon:'bi bi-person',to:'/student/profile'},
{label:'Application history',icon:'bi bi-clock-history',to:'/student/history'}]
</script>
