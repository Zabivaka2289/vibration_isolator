// vibration_isolator: компонент фильтрации для страницы «Плитка».
// Сам состояние не хранит: значения полей и функции их изменения приходят через props
// из страницы VibrationIsolatorListPage (состояние «поднято» в родителя).
import { FC } from "react";
import { Button, Form, InputGroup } from "react-bootstrap";
import "./VibrationIsolatorFilter.css";

interface Props {
  search: string; // поиск по названию
  setSearch: (value: string) => void;
  stiffnessFrom: string; // жёсткость «от», Н/мм
  setStiffnessFrom: (value: string) => void;
  stiffnessTo: string; // жёсткость «до», Н/мм
  setStiffnessTo: (value: string) => void;
  loading: boolean; // пока идёт загрузка — кнопки неактивны
  onSubmit: () => void; // кнопка «Найти»
  onReset: () => void; // кнопка «Сброс»
}

export const VibrationIsolatorFilter: FC<Props> = ({
  search, setSearch, stiffnessFrom, setStiffnessFrom, stiffnessTo, setStiffnessTo,
  loading, onSubmit, onReset,
}) => (
  <Form
    className="vibration_isolator_filter"
    onSubmit={(event) => {
      event.preventDefault(); // без перезагрузки страницы
      onSubmit();
    }}
  >
    <Form.Control
      className="vibration_isolator_filter_search"
      placeholder="Поиск по названию"
      value={search}
      onChange={(event) => setSearch(event.target.value)}
    />
    <InputGroup size="sm" className="vibration_isolator_filter_range">
      <InputGroup.Text>Жёсткость, Н/мм</InputGroup.Text>
      <Form.Control type="number" min={0} placeholder="от" value={stiffnessFrom}
        onChange={(event) => setStiffnessFrom(event.target.value)} />
      <Form.Control type="number" min={0} placeholder="до" value={stiffnessTo}
        onChange={(event) => setStiffnessTo(event.target.value)} />
    </InputGroup>
    <div className="vibration_isolator_filter_buttons">
      <Button type="submit" variant="warning" disabled={loading}>Найти</Button>
      <Button type="button" variant="outline-secondary" disabled={loading} onClick={onReset}>Сброс</Button>
    </div>
  </Form>
);
