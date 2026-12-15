// vibration_isolator: страница «Подробнее» — фото, видео, параметры и список атрибутов услуги
// (наименования дополнительных полей и их значения).
import { FC, useEffect, useState } from "react";
import { Badge, Button, Spinner, Table } from "react-bootstrap";
import { useNavigate, useParams } from "react-router-dom";
import { VibrationIsolatorImage, VibrationIsolatorVideo } from "../components/VibrationIsolatorMedia";
import { getVibrationIsolatorById } from "../modules/vibrationIsolatorApi";
import { VibrationIsolator } from "../modules/vibrationIsolatorTypes";
import { VIBRATION_ISOLATOR_ROUTES } from "../vibrationIsolatorRoutes";
import "./VibrationIsolatorPages.css";

export const VibrationIsolatorDetailPage: FC = () => {
  // useParams — id услуги из адреса /vibration_isolators/:id
  const { id } = useParams();
  const navigate = useNavigate();
  const [item, setItem] = useState<VibrationIsolator>();
  const [notFound, setNotFound] = useState(false);

  // useEffect с зависимостью [id] — загрузка при открытии и при смене id в адресе
  useEffect(() => {
    setItem(undefined);
    setNotFound(false);
    getVibrationIsolatorById(Number(id)).then((data) => (data ? setItem(data) : setNotFound(true)));
  }, [id]);

  if (notFound) return <div className="vibration_isolator_empty">Виброизолятор не найден</div>;
  if (!item) {
    return (
      <div className="vibration_isolator_loader">
        <Spinner animation="border" variant="warning" />
      </div>
    );
  }

  return (
    <div className="vibration_isolator_detail_page">
      <Button size="sm" variant="link" className="vibration_isolator_back" onClick={() => navigate(-1)}>
        ← Назад
      </Button>
      <VibrationIsolatorImage className="vibration_isolator_detail_image" src={item.image_url} alt={item.title} />
      <h2 className="vibration_isolator_detail_title">{item.title}</h2>
      <div className="vibration_isolator_detail_params">
        <Badge bg="warning" text="dark">Жёсткость: {item.stiffness} Н/мм</Badge>
        <Badge bg="warning" text="dark">Частота: {item.freq} Гц</Badge>
      </div>
      <p className="vibration_isolator_detail_text">{item.description}</p>

      <div className="vibration_isolator_section_title">Характеристики</div>
      {item.attributes.length ? (
        <Table size="sm" striped bordered className="vibration_isolator_attributes">
          <tbody>
            {item.attributes.map((attribute) => (
              <tr key={attribute.name}>
                <td>{attribute.name}</td>
                <td>{attribute.value}{attribute.unit ? ` ${attribute.unit}` : ""}</td>
              </tr>
            ))}
          </tbody>
        </Table>
      ) : (
        <div className="vibration_isolator_muted">Дополнительные характеристики не указаны</div>
      )}

      <div className="vibration_isolator_section_title">Видео</div>
      <VibrationIsolatorVideo className="vibration_isolator_detail_video" src={item.video_url} poster={item.image_url} />

      <Button variant="warning" className="w-100 mt-2" onClick={() => navigate(`${VIBRATION_ISOLATOR_ROUTES.FEED}?id=${item.id}`)}>
        Смотреть в ленте
      </Button>
    </div>
  );
};
