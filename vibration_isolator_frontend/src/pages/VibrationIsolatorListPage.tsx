// vibration_isolator: страница «Плитка» — список услуг (виброизоляторов) с фильтром по жёсткости.
import { FC, useEffect, useState } from "react";
import { Col, Row, Spinner } from "react-bootstrap";
import { useNavigate, useOutletContext } from "react-router-dom";
import { VibrationIsolatorFilter } from "../components/VibrationIsolatorFilter";
import { VibrationIsolatorCard } from "../components/VibrationIsolatorCard";
import { getVibrationIsolators } from "../modules/vibrationIsolatorApi";
import { VibrationIsolatorOutletContext } from "../VibrationIsolatorLayout";
import { VIBRATION_ISOLATOR_ROUTES } from "../vibrationIsolatorRoutes";
import "./VibrationIsolatorPages.css";

export const VibrationIsolatorListPage: FC = () => {
  // useState — состояние страницы: поля фильтра, флаг загрузки
  const [search, setSearch] = useState("");
  const [stiffnessFrom, setStiffnessFrom] = useState("");
  const [stiffnessTo, setStiffnessTo] = useState("");
  const [loading, setLoading] = useState(false);
  // useOutletContext — общий список карточек из VibrationIsolatorLayout
  const { cards, setCards } = useOutletContext<VibrationIsolatorOutletContext>();
  // useNavigate — переход на «Подробнее» по клику на карточку
  const navigate = useNavigate();

  const loadVibrationIsolators = (from = stiffnessFrom, to = stiffnessTo, text = search) => {
    setLoading(true);
    getVibrationIsolators({ search: text, stiffnessFrom: from, stiffnessTo: to }).then((items) => {
      setCards(items); // этот же список использует «Лента» для кнопки «Далее»
      setLoading(false);
    });
  };

  // useEffect с пустым списком зависимостей — выполняется один раз при монтировании страницы
  useEffect(() => {
    loadVibrationIsolators();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleReset = () => {
    setSearch("");
    setStiffnessFrom("");
    setStiffnessTo("");
    loadVibrationIsolators("", "", "");
  };

  return (
    <div className="vibration_isolator_list_page">
      <VibrationIsolatorFilter
        search={search}
        setSearch={setSearch}
        stiffnessFrom={stiffnessFrom}
        setStiffnessFrom={setStiffnessFrom}
        stiffnessTo={stiffnessTo}
        setStiffnessTo={setStiffnessTo}
        loading={loading}
        onSubmit={() => loadVibrationIsolators()}
        onReset={handleReset}
      />

      {loading && (
        <div className="vibration_isolator_loader">
          <Spinner animation="border" variant="warning" />
        </div>
      )}

      {!loading && !cards.length && (
        <div className="vibration_isolator_empty">Ничего не найдено — измените фильтр</div>
      )}

      {!loading && (
        <Row xs={2} className="g-2">
          {cards.map((item) => (
            <Col key={item.id}>
              <VibrationIsolatorCard
                item={item}
                onClick={() => navigate(`${VIBRATION_ISOLATOR_ROUTES.DETAIL}/${item.id}`)}
              />
            </Col>
          ))}
        </Row>
      )}
    </div>
  );
};
