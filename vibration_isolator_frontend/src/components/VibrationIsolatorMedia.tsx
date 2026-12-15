// vibration_isolator: изображение и видео услуги с подстановкой файлов ПО УМОЛЧАНИЮ.
// Файлы по умолчанию лежат в самом проекте (папка public):
//   /vibration_isolator_default.png — если поле image_url пустое или файл не загрузился
//   /vibration_isolator_default.mp4 — если поле video_url пустое или видео не загрузилось
import { FC, useState } from "react";

export const VIBRATION_ISOLATOR_DEFAULT_IMAGE = "/vibration_isolator_default.png";
export const VIBRATION_ISOLATOR_DEFAULT_VIDEO = "/vibration_isolator_default.mp4";

interface ImageProps {
  src: string; // image_url услуги, может быть пустым
  alt: string;
  className?: string;
}

export const VibrationIsolatorImage: FC<ImageProps> = ({ src, alt, className }) => {
  const [failed, setFailed] = useState(false); // файл не загрузился → тоже по умолчанию
  return (
    <img
      className={className}
      src={!src || failed ? VIBRATION_ISOLATOR_DEFAULT_IMAGE : src}
      alt={alt}
      onError={() => setFailed(true)}
    />
  );
};

interface VideoProps {
  src: string; // video_url услуги, может быть пустым
  poster: string; // image_url — кадр до запуска видео
  className?: string;
}

export const VibrationIsolatorVideo: FC<VideoProps> = ({ src, poster, className }) => {
  const [failed, setFailed] = useState(false);
  return (
    <video
      key={src} // новый src → новый элемент video, видео перезапускается
      className={className}
      src={!src || failed ? VIBRATION_ISOLATOR_DEFAULT_VIDEO : src}
      poster={poster || VIBRATION_ISOLATOR_DEFAULT_IMAGE}
      onError={() => setFailed(true)}
      autoPlay
      loop
      muted
      playsInline
    />
  );
};
