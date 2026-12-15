// vibration_isolator: типы данных фронтенда (совпадают с ответами REST API бэкенда)

// Дополнительное поле услуги: наименование атрибута, значение, единица измерения
export interface VibrationIsolatorAttribute {
  name: string;
  value: string;
  unit: string | null;
}

// Услуга — виброизолятор
export interface VibrationIsolator {
  id: number;
  title: string;
  stiffness: number; // жёсткость, Н/мм — поле по теме, по нему фильтр
  freq: number; // собственная частота, Гц — второе поле по теме
  description: string;
  image_url: string; // пустая строка — показываем изображение по умолчанию
  video_url: string; // пустая строка — показываем видео по умолчанию
  attributes: VibrationIsolatorAttribute[];
}

// Фильтр плитки: поиск по названию и жёсткость «от — до»
export interface VibrationIsolatorFilters {
  search: string;
  stiffnessFrom: string;
  stiffnessTo: string;
}
