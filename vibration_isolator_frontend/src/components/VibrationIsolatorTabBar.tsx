// vibration_isolator: нижняя панель навигации (navbar) из 4 пунктов.
// Доступны только «Лента» и «Плитка»; «Добавить» и «Вход» — неактивны (появятся в следующих ЛР).
import { FC } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { Nav } from "react-bootstrap";
import { VIBRATION_ISOLATOR_ROUTES, VIBRATION_ISOLATOR_ROUTE_LABELS } from "../vibrationIsolatorRoutes";
import "./VibrationIsolatorTabBar.css";

const VIBRATION_ISOLATOR_TABS = [
  { key: "FEED", icon: "▶", enabled: true },
  { key: "ADD", icon: "＋", enabled: false },
  { key: "LIST", icon: "▦", enabled: true },
  { key: "LOGIN", icon: "👤", enabled: false },
] as const;

export const VibrationIsolatorTabBar: FC = () => {
  const navigate = useNavigate();
  const location = useLocation();

  const isActive = (key: string) =>
    key === "LIST"
      ? location.pathname === VIBRATION_ISOLATOR_ROUTES.LIST
      : key === "FEED" && location.pathname.startsWith(VIBRATION_ISOLATOR_ROUTES.FEED);

  return (
    <Nav className="vibration_isolator_tabbar">
      {VIBRATION_ISOLATOR_TABS.map((tab) => (
        <Nav.Link
          key={tab.key}
          as="button"
          disabled={!tab.enabled}
          className={`vibration_isolator_tab ${isActive(tab.key) ? "active" : ""}`}
          onClick={() => navigate(VIBRATION_ISOLATOR_ROUTES[tab.key])}
        >
          <span className="vibration_isolator_tab_icon">{tab.icon}</span>
          {VIBRATION_ISOLATOR_ROUTE_LABELS[tab.key]}
        </Nav.Link>
      ))}
    </Nav>
  );
};
