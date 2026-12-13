<!--ASTROLoger\frontend\src\components\OpticalTrainForm.vue-->

<template>
  <v-card class="optical-train-form-card">
    <v-card-title>{{ isEdit ? t('equipment.editTrain') : t('equipment.newTrain') }}</v-card-title>
    <v-card-text>
      <v-form ref="form" v-model="valid">

        <v-text-field
          v-model="local.name"
          :label="t('equipment.trainName')"
          :rules="nameRules"
          :error-messages="nameError"
          @input="nameError = ''"
          required
        ></v-text-field>

        <v-textarea v-model="local.description" :label="t('equipment.trainDescription')"></v-textarea>

        <Select
          v-model="local.equipment_ids"
          :items="equipmentItems"
          item-title="name"
          item-value="id"
          :label="t('equipment.trainEquipment')"
          multiple
          chips
          :rules="equipmentRules"
          :error-messages="equipmentError"
          :menu-props="{ contentClass: 'optical-train-form-select-menu' }"
        />

      </v-form>
    </v-card-text>
    <v-card-actions>
      <v-spacer></v-spacer>
      <v-btn class="optical-train-form-cancel-btn" @click="$emit('close')">{{ t('common.cancel') }}</v-btn>
      <v-btn color="primary" @click="submit" :disabled="!valid">{{ t('common.save') }}</v-btn>
    </v-card-actions>
  </v-card>
</template>

<script setup>
import { ref, reactive, watch, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { useEquipmentStore } from '../stores/equipmentStore'
import Select from './elements/Select.vue'

const props = defineProps({ train: Object, isEdit: Boolean })
const emit = defineEmits(['save', 'close'])
const { t } = useI18n()

const equipmentStore = useEquipmentStore()
const valid = ref(false)
const nameError = ref('')


const equipmentError = ref('')

const nameRules = [
  v => !!v?.trim() || t('equipment.trainNameRequired')
]

const equipmentRules = [
  v => (Array.isArray(v) && v.length > 0) || t('equipment.trainEquipmentRequired')
]

const form = ref(null)


const local = reactive({
  name: '',
  description: '',
  equipment_ids: []
})

const equipmentItems = computed(() => equipmentStore.items)

watch(() => props.train, (newVal) => {
  if (newVal) {
    local.name = newVal.name || ''
    local.description = newVal.description || ''
    local.equipment_ids = newVal.equipment?.map(e => e.id) || []
  } else {
    local.name = ''
    local.description = ''
    local.equipment_ids = []
  }
}, { immediate: true })

async function submit() {
  nameError.value = ''
  equipmentError.value = ''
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
