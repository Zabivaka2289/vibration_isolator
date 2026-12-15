// vibration_isolator: адреса страниц и подписи нижней панели навигации
export const VIBRATION_ISOLATOR_ROUTES = {
  FEED: "/feed",
  ADD: "/add",
  LIST: "/",
  LOGIN: "/login",
  DETAIL: "/vibration_isolators",
};

export type VibrationIsolatorRouteKey = keyof typeof VIBRATION_ISOLATOR_ROUTES;

export const VIBRATION_ISOLATOR_ROUTE_LABELS: { [key in VibrationIsolatorRouteKey]: string } = {
  FEED: "Лента",
  ADD: "Добавить",
  LIST: "Плитка",
  LOGIN: "Вход",
  DETAIL: "Подробнее",
};
