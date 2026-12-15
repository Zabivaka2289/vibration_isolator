// vibration_isolator: карточка услуги для страницы «Плитка» (компонент React-Bootstrap Card)
import { FC } from "react";
import { Badge, Card } from "react-bootstrap";
import { VibrationIsolator } from "../modules/vibrationIsolatorTypes";
import { VibrationIsolatorImage } from "./VibrationIsolatorMedia";
import "./VibrationIsolatorCard.css";

interface Props {
  item: VibrationIsolator; // данные услуги из mock
  onClick: () => void; // переход на страницу «Подробнее»
}

export const VibrationIsolatorCard: FC<Props> = ({ item, onClick }) => (
  <Card className="vibration_isolator_card" onClick={onClick}>
    <VibrationIsolatorImage className="vibration_isolator_card_image card-img-top" src={item.image_url} alt={item.title} />
    <Card.Body className="vibration_isolator_card_body">
      <Card.Title className="vibration_isolator_card_title">{item.title}</Card.Title>
      <div className="vibration_isolator_card_params">
        <Badge bg="dark" text="warning">{item.stiffness} Н/мм</Badge>
        <Badge bg="dark" text="warning">{item.freq} Гц</Badge>
      </div>
      <Card.Text className="vibration_isolator_card_text">{item.description}</Card.Text>
    </Card.Body>
  </Card>
);
