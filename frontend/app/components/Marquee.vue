<script setup lang="ts">
const props = defineProps<{ used: number; max: number; hintAfter: number; state: string }>()
const bulbs = computed(() =>
  Array.from({ length: props.max }, (_, i) => ({
    lit: props.state === 'won' ? true : props.state === 'active' ? i < props.max - props.used : false,
    gap: i === props.max - props.hintAfter,
  })),
)
</script>

<template>
  <div class="marquee" :class="{ chase: state === 'won' }" role="img" :aria-label="`${max - used} of ${max} questions left`">
    <span
      v-for="(bulb, i) in bulbs"
      :key="i"
      class="bulb"
      :class="{ lit: bulb.lit, gap: bulb.gap }"
      :style="{ '--i': i }"
    />
  </div>
</template>
