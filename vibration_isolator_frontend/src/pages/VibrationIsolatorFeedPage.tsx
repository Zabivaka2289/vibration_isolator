// vibration_isolator: страница «Лента» — одна карточка на весь экран (как в TikTok):
// видео на фоне, параметры справа, кнопки «Далее» и «Подробнее».
// Порядок карточек — общий список cards (тот, что показан на «Плитке»).
import { FC, useMemo } from "react";
import { Badge, Button } from "react-bootstrap";
import { useNavigate, useOutletContext, useSearchParams } from "react-router-dom";
import { VibrationIsolatorVideo } from "../components/VibrationIsolatorMedia";
import { VibrationIsolatorOutletContext } from "../VibrationIsolatorLayout";
import { VIBRATION_ISOLATOR_ROUTES } from "../vibrationIsolatorRoutes";
import "./VibrationIsolatorPages.css";

export const VibrationIsolatorFeedPage: FC = () => {
  const { cards } = useOutletContext<VibrationIsolatorOutletContext>();
  // useSearchParams — id текущей карточки в адресе: /feed?id=3 (без id — первая карточка)
  const [searchParams, setSearchParams] = useSearchParams();
  const navigate = useNavigate();
  const id = Number(searchParams.get("id"));

  // useMemo — индекс текущей карточки пересчитывается только при смене id или списка
  const index = useMemo(() => {
    const found = cards.findIndex((item) => item.id === id);
    return found === -1 ? 0 : found;
  }, [cards, id]);

  if (!cards.length) {
    return <div className="vibration_isolator_empty">Лента пуста — сбросьте фильтр на «Плитке»</div>;
  }

  const item = cards[index];
  // «Далее» — следующая карточка по порядку в списке, после последней — снова первая
  const handleNext = () => setSearchParams({ id: String(cards[(index + 1) % cards.length].id) });

  return (
    <div className="vibration_isolator_feed_page">
      <VibrationIsolatorVideo className="vibration_isolator_feed_video" src={item.video_url} poster={item.image_url} />
      <div className="vibration_isolator_feed_counter">{index + 1} / {cards.length}</div>
      <div className="vibration_isolator_feed_overlay">
        <div className="vibration_isolator_feed_title">{item.title}</div>
        <div className="vibration_isolator_feed_params">
          <Badge bg="warning" text="dark">Жёсткость: {item.stiffness} Н/мм</Badge>
          <Badge bg="warning" text="dark">Частота: {item.freq} Гц</Badge>
        </div>
        <div className="vibration_isolator_feed_text">{item.description}</div>
        <div className="vibration_isolator_feed_buttons">
          <Button variant="outline-light" onClick={() => navigate(`${VIBRATION_ISOLATOR_ROUTES.DETAIL}/${item.id}`)}>
            Подробнее
          </Button>
          <Button variant="warning" onClick={handleNext}>Далее ↓</Button>
        </div>
      </div>
    </div>
  );
};
