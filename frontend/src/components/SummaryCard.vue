<template><section class="summary-panel"><header><h2>{{ title }}</h2><RouterLink :to="link">View all</RouterLink></header><dl><div v-for="row in rows" :key="row.label"><dt>{{ row.label }}</dt><dd>{{ row.value }}</dd></div></dl></section></template>
<script setup>defineProps({title:String,link:String,rows:{type:Array,default:()=>[]}})</script>
