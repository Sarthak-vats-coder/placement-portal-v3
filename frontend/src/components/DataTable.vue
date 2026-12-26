<template>
  <section class="data-panel">
    <header class="data-header"><h2>{{ title }}</h2><span class="record-count">{{ filtered.length }} {{ filtered.length === 1 ? 'record' : 'records' }}</span></header>
    <div v-if="searchable && rows.length > 4" class="table-tools"><label :for="searchId" class="visually-hidden">Search {{ title }}</label><div class="table-search"><i class="bi bi-search" aria-hidden="true"></i><input :id="searchId" v-model="query" class="form-control" type="search" :placeholder="`Search ${title.toLowerCase()}`"></div></div>
    <div class="table-responsive" tabindex="0" :aria-label="title"><table class="data-table"><thead><tr>
      <th v-for="column in columns" :key="column.key" scope="col" :aria-sort="sortKey === column.key ? (ascending ? 'ascending' : 'descending') : undefined"><button v-if="sortable && column.key !== 'actions'" type="button" class="table-sort" @click="sort(column.key)">{{ column.label }}<i :class="sortKey === column.key ? (ascending ? 'bi bi-sort-up' : 'bi bi-sort-down') : 'bi bi-arrow-down-up'" aria-hidden="true"></i></button><span v-else>{{ column.label }}</span></th>
    </tr></thead><tbody>
      <tr v-for="(row,index) in visibleRows" :key="row.id ?? row.application_id ?? index"><td v-for="column in columns" :key="column.key"><slot :name="column.key" :row="row">{{ row[column.key] ?? '—' }}</slot></td></tr>
      <tr v-if="!filtered.length"><td :colspan="columns.length" class="empty-table"><i class="bi bi-inbox" aria-hidden="true"></i><strong>{{ query ? 'No matching records' : 'No records found' }}</strong><span>{{ query ? 'Try a different search.' : 'Records will appear here when available.' }}</span></td></tr>
    </tbody></table></div>
    <footer v-if="filtered.length > pageSize" class="table-pagination"><span>{{ (page-1)*pageSize+1 }} to {{ Math.min(page*pageSize,filtered.length) }} of {{ filtered.length }}</span><div><button class="btn btn-outline-secondary btn-sm" type="button" :disabled="page === 1" @click="page--">Previous</button><button class="btn btn-outline-secondary btn-sm" type="button" :disabled="page >= pageCount" @click="page++">Next</button></div></footer>
  </section>
</template>
<script setup>
import { computed, ref, watch, useId } from 'vue'
const props = defineProps({title:{type:String,default:'Records'},columns:{type:Array,default:()=>[]},rows:{type:Array,default:()=>[]},searchable:{type:Boolean,default:true},sortable:{type:Boolean,default:true},pageSize:{type:Number,default:10}})
const query=ref(''),sortKey=ref(''),ascending=ref(true),page=ref(1),searchId=useId()
const filtered=computed(()=>{
  const term=query.value.trim().toLocaleLowerCase()
  const rows=props.rows.filter(row=>!term || props.columns.some(column=>String(row[column.key]??'').toLocaleLowerCase().includes(term)))
  if(sortKey.value) rows.sort((a,b)=>String(a[sortKey.value]??'').localeCompare(String(b[sortKey.value]??''),undefined,{numeric:true,sensitivity:'base'})*(ascending.value?1:-1))
  return rows
})
const pageCount=computed(()=>Math.max(1,Math.ceil(filtered.value.length/props.pageSize)))
const visibleRows=computed(()=>filtered.value.slice((page.value-1)*props.pageSize,page.value*props.pageSize))
watch(query,()=>{page.value=1})
watch(pageCount,count=>{page.value=Math.min(page.value,count)})
function sort(key){ if(sortKey.value===key) ascending.value=!ascending.value; else {sortKey.value=key;ascending.value=true};page.value=1 }
</script>


