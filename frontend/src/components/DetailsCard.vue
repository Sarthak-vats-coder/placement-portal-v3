<template>
  <section class="details-panel">
    <header class="data-header"><h2>{{ title }}</h2></header>
    <dl class="detail-grid"><div v-for="field in fields" :key="field.key" :class="['detail-field',field.span === 12 ? 'detail-wide' : '']"><dt>{{ field.label }}</dt><dd><slot :name="field.key" :field="field">{{ field.value ?? '—' }}</slot></dd></div></dl>
    <footer v-if="actions.length" class="detail-actions"><button v-for="action in actions" :key="action.label" type="button" class="btn btn-primary" @click="action.onClick" :disabled="action.disabled">{{ action.label }}</button></footer>
  </section>
</template>
<script setup>
defineProps({title:String,fields:{type:Array,default:()=>[]},actions:{type:Array,default:()=>[]}})
</script>
