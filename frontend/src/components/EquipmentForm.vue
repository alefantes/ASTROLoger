<!--ASTROLoger\frontend\src\components\EquipmentForm.vue-->

<template>
  <v-card class="equipment-form-card">
    <v-card-title>{{ isEdit ? $t('equipment.edit') : $t('equipment.add') }}</v-card-title>
    <v-card-text>
      <v-form ref="form" v-model="valid">

        <v-text-field
          v-model="local.name"
          :label="$t('equipment.name')"
          :rules="nameRules"
          :error-messages="nameError"
          @input="nameError = ''"
          required
        ></v-text-field>

        <Select
          v-model="local.category" 
          :items="categories" 
          item-title="title" 
          item-value="value"
          :label="$t('equipment.category')" 
          required
        />
        
        <v-text-field v-model="local.brand" :label="$t('equipment.brand')"></v-text-field>
        <v-text-field v-model="local.model" :label="$t('equipment.model')"></v-text-field>
        <v-textarea v-model="local.notes" :label="$t('equipment.notes')"></v-textarea>
      </v-form>
    </v-card-text>
    <v-card-actions>
      <v-spacer></v-spacer>
      <v-btn class="equipment-form-cancel-btn" @click="$emit('close')">{{ $t('common.cancel') }}</v-btn>
      <v-btn color="primary" @click="submit" :disabled="!valid">{{ $t('common.save') }}</v-btn>
    </v-card-actions>
  </v-card>
</template>

<script setup>
import { ref, reactive, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import Select from './elements/Select.vue'

const { t } = useI18n()
const props = defineProps({ equipment: Object, isEdit: Boolean })
const emit = defineEmits(['save', 'close'])

const valid = ref(false)
const nameError = ref('')

const local = reactive({
  name: '',
  category: '',
  brand: '',
  model: '',
  notes: ''
})

const categories = [
  { title: t('equipment.categories.telescope'), value: 'telescope' },
  { title: t('equipment.categories.camera'), value: 'camera' },
  { title: t('equipment.categories.mount'), value: 'mount' },
  { title: t('equipment.categories.filter'), value: 'filter' },
  { title: t('equipment.categories.accessory'), value: 'accessory' },
  { title: t('equipment.categories.guide'), value: 'guide' },
  { title: t('equipment.categories.pc'), value: 'pc' },
  { title: t('equipment.categories.filter_wheel'), value: 'filter_wheel' },
  { title: t('equipment.categories.focuser'), value: 'focuser' },
  { title: t('equipment.categories.rotator'), value: 'rotator' },
  {title: t('equipment.categories.flat'), value: 'flat' },
  {title: t('equipment.categories.corrector'), value: 'corrector' }
]

const nameRules = [
  v => !!v?.trim() || t('equipment.nameRequired')
]

const form = ref(null)

watch(() => props.equipment, (newVal) => {
  if (newVal) {
    local.name = newVal.name || ''
    local.category = newVal.category || ''
    local.brand = newVal.brand || ''
    local.model = newVal.model || ''
    local.notes = newVal.notes || ''
  } else {
    local.name = ''
    local.category = ''
    local.brand = ''
    local.model = ''
    local.notes = ''
  }
}, { immediate: true })


async function submit() {
  nameError.value = ''
  const result = await form.value.validate()
  if (!result.valid) {
    return
  }
  emit('save', { ...local }, (errorMsg) => {
    if (errorMsg) {
      nameError.value = errorMsg
    }
  })
}

</script>
