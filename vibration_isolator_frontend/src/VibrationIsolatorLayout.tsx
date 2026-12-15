// vibration_isolator: общая оболочка приложения — «телефон» фиксированного размера 390×844,
// шапка, место для страницы (Outlet) и нижняя панель навигации.
// Список карточек cards хранится ЗДЕСЬ и передаётся страницам через Outlet context React Router
// (это не React Context — его в курсе использовать нельзя, и не Redux).
import { FC, useState } from "react";
import { Outlet } from "react-router-dom";
import { VibrationIsolator } from "./modules/vibrationIsolatorTypes";
import { VIBRATION_ISOLATOR_MOCK } from "./modules/vibrationIsolatorMock";
import { VibrationIsolatorTabBar } from "./components/VibrationIsolatorTabBar";
import "./VibrationIsolatorLayout.css";

export interface VibrationIsolatorOutletContext {
  cards: VibrationIsolator[]; // текущий список (после фильтра на «Плитке») — порядок для кнопки «Далее»
  setCards: (cards: VibrationIsolator[]) => void;
}

export const VibrationIsolatorLayout: FC = () => {
  const [cards, setCards] = useState<VibrationIsolator[]>(VIBRATION_ISOLATOR_MOCK);

  return (
    <div className="vibration_isolator_page_bg">
      <div className="vibration_isolator_phone" data-bs-theme="dark">
        <header className="vibration_isolator_header">Виброизоляция</header>
        <main className="vibration_isolator_content">
          <Outlet context={{ cards, setCards }} />
        </main>
        <VibrationIsolatorTabBar />
      </div>
    </div>
  );
};
