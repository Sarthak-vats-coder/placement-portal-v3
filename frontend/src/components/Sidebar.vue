<template>
  <aside class="portal-sidebar">
    <div class="workspace-identity"><div class="avatar" aria-hidden="true">{{ user.name?.charAt(0).toUpperCase() || 'P' }}</div><div class="identity-copy"><strong>{{ user.name || 'Workspace' }}</strong><span>{{ roleName }}</span></div></div>
    <nav class="sidebar-nav" aria-label="Workspace navigation">
      <RouterLink v-for="item in items" :key="item.to" :to="item.to" class="sidebar-link" active-class="is-active"><i :class="item.icon" aria-hidden="true"></i><span>{{ item.label }}</span></RouterLink>
    </nav>
    <div class="sidebar-footer"><i class="bi bi-mortarboard" aria-hidden="true"></i><span>Campus recruitment</span></div>
  </aside>
</template>
<script setup>
import { computed } from 'vue'
const props = defineProps({ user: {type:Object, required:true}, items: {type:Array, default:()=>[]} })
const roleName = computed(() => ({ADMIN:'Administrator',STUDENT:'Student',COMPANY:'Recruiter'})[props.user.role] || 'Loading workspace')
</script>
