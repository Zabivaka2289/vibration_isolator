// vibration_isolator: mock-объекты — в ЛР-5 содержимое карточек берётся ТОЛЬКО отсюда, без бэкенда.
// Пустые image_url / video_url — для проверки изображения и видео по умолчанию.
import { VibrationIsolator } from "./vibrationIsolatorTypes";

const MOCK = "/vibration_isolator_mock";

export const VIBRATION_ISOLATOR_MOCK: VibrationIsolator[] = [
  {
    id: 1,
    title: "Пружинный АР-120",
    stiffness: 45,
    freq: 4.2,
    description: "Пружинный виброизолятор для насосов и вентиляторов. Снижение вибрации до 85%. Нагрузка до 120 кг.",
    image_url: `${MOCK}/vibro1.png`,
    video_url: `${MOCK}/vibro1.mp4`,
    attributes: [
      { name: "Максимальная нагрузка", value: "120", unit: "кг" },
      { name: "Материал", value: "Сталь 65Г, резиновые прокладки", unit: null },
      { name: "Габариты (Д×Ш×В)", value: "120×120×95", unit: "мм" },
      { name: "Рабочая температура", value: "−40…+80", unit: "°C" },
      { name: "Эффективность виброизоляции", value: "85", unit: "%" },
    ],
  },
  {
    id: 2,
    title: "Резинометаллический РМ-80",
    stiffness: 32,
    freq: 6.8,
    description: "Для вентиляционных установок. Высокая демпфирующая способность. Нагрузка до 80 кг.",
    image_url: `${MOCK}/vibro2.png`,
    video_url: `${MOCK}/vibro2.mp4`,
    attributes: [
      { name: "Максимальная нагрузка", value: "80", unit: "кг" },
      { name: "Материал", value: "Резина НО-68, сталь Ст3", unit: null },
      { name: "Габариты (Д×Ш×В)", value: "60×60×45", unit: "мм" },
      { name: "Рабочая температура", value: "−30…+70", unit: "°C" },
      { name: "Эффективность виброизоляции", value: "75", unit: "%" },
    ],
  },
  {
    id: 3,
    title: "Пружинный ПВ-200",
    stiffness: 78,
    freq: 3.1,
    description: "Для тяжёлого оборудования. Нагрузка до 200 кг. Низкая собственная частота.",
    image_url: `${MOCK}/vibro3.png`,
    video_url: "",
    attributes: [
      { name: "Максимальная нагрузка", value: "200", unit: "кг" },
      { name: "Материал", value: "Сталь 60С2А", unit: null },
      { name: "Габариты (Д×Ш×В)", value: "160×160×130", unit: "мм" },
      { name: "Рабочая температура", value: "−40…+90", unit: "°C" },
      { name: "Эффективность виброизоляции", value: "90", unit: "%" },
    ],
  },
  {
    id: 4,
    title: "Резинометаллический РМ-150",
    stiffness: 55,
    freq: 5.0,
    description: "Универсальный. Нагрузка до 150 кг. Для компрессоров и насосов.",
    image_url: "",
    video_url: "",
    attributes: [
      { name: "Максимальная нагрузка", value: "150", unit: "кг" },
      { name: "Материал", value: "Резина НО-68, сталь Ст3", unit: null },
      { name: "Габариты (Д×Ш×В)", value: "80×80×55", unit: "мм" },
      { name: "Рабочая температура", value: "−30…+70", unit: "°C" },
    ],
  },
  {
    id: 5,
    title: "Пружинный АР-90",
    stiffness: 28,
    freq: 7.5,
    description: "Компактный, для малогабаритного оборудования. Нагрузка до 90 кг.",
    image_url: `${MOCK}/vibro5.png`,
    video_url: "",
    attributes: [
      { name: "Максимальная нагрузка", value: "90", unit: "кг" },
      { name: "Материал", value: "Сталь 65Г", unit: null },
      { name: "Габариты (Д×Ш×В)", value: "90×90×70", unit: "мм" },
    ],
  },
  {
    id: 6,
    title: "Пружинный ТЕСТ-60",
    stiffness: 60,
    freq: 4.8,
    description: "Тестовая карточка без фото и видео — показывает изображение и видео по умолчанию.",
    image_url: "",
    video_url: "",
    attributes: [],
  },
];
