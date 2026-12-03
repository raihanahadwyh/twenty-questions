<script setup lang="ts">
const canvas = ref<HTMLCanvasElement | null>(null)
let frame = 0

onMounted(() => {
  const el = canvas.value
  if (!el || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
  const ctx = el.getContext('2d')!
  const resize = () => ((el.width = window.innerWidth), (el.height = window.innerHeight))
  resize()
  window.addEventListener('resize', resize)
  const colors = ['#ffd23f', '#f4efe2', '#3ddc84', '#ff5d6c', '#7aa2ff', '#ff9bd2']
  const pieces = Array.from({ length: 160 }, () => ({
    x: Math.random() * el.width,
    y: -Math.random() * el.height * 0.6,
    w: 6 + Math.random() * 8,
    h: 10 + Math.random() * 10,
    vy: 2 + Math.random() * 4,
    vx: -1.5 + Math.random() * 3,
    angle: Math.random() * Math.PI,
    spin: -0.2 + Math.random() * 0.4,
    color: colors[Math.floor(Math.random() * colors.length)],
  }))
  const start = performance.now()
  const draw = (now: number) => {
    ctx.clearRect(0, 0, el.width, el.height)
    for (const p of pieces) {
      p.x += p.vx
      p.y += p.vy
      p.angle += p.spin
      ctx.save()
      ctx.translate(p.x, p.y)
      ctx.rotate(p.angle)
      ctx.fillStyle = p.color
      ctx.fillRect(-p.w / 2, -p.h / 2, p.w, p.h)
      ctx.restore()
    }
    if (now - start < 4500) frame = requestAnimationFrame(draw)
    else ctx.clearRect(0, 0, el.width, el.height)
  }
  frame = requestAnimationFrame(draw)
  onBeforeUnmount(() => {
    cancelAnimationFrame(frame)
    window.removeEventListener('resize', resize)
  })
})
</script>

<template>
  <canvas ref="canvas" class="confetti" aria-hidden="true" />
</template>
