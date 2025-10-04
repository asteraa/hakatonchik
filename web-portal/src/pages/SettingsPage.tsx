import React, { useState } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  TextField,
  Button,
  Alert,
  Divider,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Grid,
} from '@mui/material';
import {
  Person,
  Email,
  Business,
  Security,
  Settings,
} from '@mui/icons-material';

interface User {
  id: number;
  username: string;
  email: string;
  full_name: string;
  role: string;
  department?: string;
  is_active: boolean;
}

interface SettingsPageProps {
  user: User;
}

const SettingsPage: React.FC<SettingsPageProps> = ({ user }) => {
  const [settings, setSettings] = useState({
    api_url: 'http://localhost:8000',
    notifications_enabled: true,
    auto_refresh: true,
    refresh_interval: 30,
  });

  const handleSaveSettings = () => {
    // Здесь можно добавить логику сохранения настроек
    console.log('Настройки сохранены:', settings);
  };

  const getRoleText = (role: string) => {
    switch (role) {
      case 'admin':
        return 'Администратор';
      case 'manager':
        return 'Менеджер';
      case 'security':
        return 'ИБ';
      case 'user':
        return 'Пользователь';
      default:
        return role;
    }
  };

  return (
    <Box>
      <Typography variant="h4" gutterBottom sx={{ mb: 3 }}>
        Настройки
      </Typography>

      <Box sx={{ display: 'flex', flexDirection: 'column', gap: 3 }}>
        {/* Информация о пользователе */}
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              Информация о пользователе
            </Typography>
            
            <List>
              <ListItem>
                <ListItemIcon>
                  <Person />
                </ListItemIcon>
                <ListItemText
                  primary="Полное имя"
                  secondary={user.full_name}
                />
              </ListItem>
              
              <ListItem>
                <ListItemIcon>
                  <Email />
                </ListItemIcon>
                <ListItemText
                  primary="Email"
                  secondary={user.email}
                />
              </ListItem>
              
              <ListItem>
                <ListItemIcon>
                  <Business />
                </ListItemIcon>
                <ListItemText
                  primary="Отдел"
                  secondary={user.department || 'Не указан'}
                />
              </ListItem>
              
              <ListItem>
                <ListItemIcon>
                  <Security />
                </ListItemIcon>
                <ListItemText
                  primary="Роль"
                  secondary={getRoleText(user.role)}
                />
              </ListItem>
            </List>
          </CardContent>
        </Card>

        {/* Настройки приложения */}
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              Настройки приложения
            </Typography>
            
            <TextField
              fullWidth
              label="URL API сервера"
              value={settings.api_url}
              onChange={(e) => setSettings({ ...settings, api_url: e.target.value })}
              sx={{ mb: 2 }}
            />
            
            <TextField
              fullWidth
              label="Интервал обновления (секунды)"
              type="number"
              value={settings.refresh_interval}
              onChange={(e) => setSettings({ ...settings, refresh_interval: parseInt(e.target.value) })}
              sx={{ mb: 2 }}
            />
            
            <Button
              variant="contained"
              onClick={handleSaveSettings}
              startIcon={<Settings />}
            >
              Сохранить настройки
            </Button>
          </CardContent>
        </Card>

        {/* Системная информация */}
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              Системная информация
            </Typography>
            
            <Alert severity="info" sx={{ mb: 2 }}>
              KeyKeeper Web Portal v1.0.0
            </Alert>
            
            <Typography variant="body2" color="textSecondary">
              Система управления корпоративными секретами KeyKeeper предоставляет безопасный способ 
              запроса, согласования и использования конфиденциальной информации.
            </Typography>
            
            <Divider sx={{ my: 2 }} />
            
            <Typography variant="body2" color="textSecondary">
              <strong>Возможности системы:</strong>
            </Typography>
            <ul>
              <li>Безопасное хранение секретов в OpenBao</li>
              <li>Система заявок на доступ с многоуровневым согласованием</li>
              <li>Аудит всех операций с секретами</li>
              <li>Уведомления о статусе заявок</li>
              <li>Ролевая модель доступа</li>
            </ul>
          </CardContent>
        </Card>
      </Box>
    </Box>
  );
};

export default SettingsPage;
