<!--ASTROLoger\frontend\src\components\QuillEditor.vue-->

<template>
  <div class="quill-editor-wrapper">
    <QuillEditor
      v-model:content="localContent"
      contentType="html"
      theme="snow"
      :toolbar="toolbarOptions"
    />
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { QuillEditor } from '@vueup/vue-quill'
import '@vueup/vue-quill/dist/vue-quill.snow.css'
import DOMPurify from 'dompurify'

const props = defineProps({
  modelValue: { type: String, default: '' }
})
const emit = defineEmits(['update:modelValue'])
const localContent = ref(props.modelValue)

watch(() => props.modelValue, (newVal) => {
  if (newVal !== localContent.value) localContent.value = newVal
})
watch(localContent, (newVal) => {
  const clean = DOMPurify.sanitize(newVal, {
    ALLOWED_TAGS: ['b', 'strong', 'i', 'em', 'u', 's', 'p', 'br', 'ul', 'ol', 'li', 'a', 'h3', 'h4', 'pre', 'code', 'blockquote'],
    ALLOWED_ATTR: ['href', 'target', 'rel']
  })
  if (clean !== props.modelValue) emit('update:modelValue', clean)
})

const toolbarOptions = [
  ['bold', 'italic', 'underline', 'strike'],
  ['blockquote', 'code-block'],
  [{ list: 'ordered' }, { list: 'bullet' }],
  ['link'],
  ['clean']
]
</script>

<style>
@import '@vueup/vue-quill/dist/vue-quill.snow.css';
.quill-editor-wrapper .ql-container { min-height: 300px; }
.quill-editor-wrapper .ql-editor { min-height: 250px; }
</style>