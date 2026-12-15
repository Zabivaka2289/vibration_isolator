// vibration_isolator: модуль получения данных.
// ЛР-5: работаем БЕЗ бэкенда — функции возвращают Promise с данными из mock-объектов,
// поэтому страницы уже написаны асинхронно и в ЛР-7 сюда подставится fetch("/api/vibration_isolators").
import { VIBRATION_ISOLATOR_MOCK } from "./vibrationIsolatorMock";
import { VibrationIsolator, VibrationIsolatorFilters } from "./vibrationIsolatorTypes";

const VIBRATION_ISOLATOR_DELAY_MS = 300; // имитация задержки сети, чтобы был виден Spinner

const vibrationIsolatorDelay = <T,>(data: T): Promise<T> =>
  new Promise((resolve) => setTimeout(() => resolve(data), VIBRATION_ISOLATOR_DELAY_MS));

// Список для плитки: фильтр по названию и по жёсткости «от — до»
export const getVibrationIsolators = (filters: VibrationIsolatorFilters): Promise<VibrationIsolator[]> => {
  const search = filters.search.trim().toLowerCase();
  const from = filters.stiffnessFrom === "" ? -Infinity : Number(filters.stiffnessFrom);
  const to = filters.stiffnessTo === "" ? Infinity : Number(filters.stiffnessTo);
  const result = VIBRATION_ISOLATOR_MOCK.filter(
    (item) =>
      item.title.toLowerCase().includes(search) && item.stiffness >= from && item.stiffness <= to
  );
  return vibrationIsolatorDelay(result);
};

// Одна услуга по id — для страницы «Подробнее»
export const getVibrationIsolatorById = (id: number): Promise<VibrationIsolator | undefined> =>
  vibrationIsolatorDelay(VIBRATION_ISOLATOR_MOCK.find((item) => item.id === id));
