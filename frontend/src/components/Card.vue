<template>
  <article class="panel">
    <div class="panel-head">
      <div>
        <h2>{{ title }}</h2>
        <p v-if="muted">{{ muted }}</p>
      </div>
    </div>
    <slot></slot>
  </article>
</template>

<script setup lang="ts">
defineProps<{
  title: string
  muted?: string
}>()
</script>
