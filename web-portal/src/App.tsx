import React, { useState, useEffect } from 'react';
import {
  AppBar,
  Toolbar,
  Typography,
  Container,
  Box,
  Button,
  IconButton,
  Menu,
  MenuItem,
  Avatar,
  Badge,
  Drawer,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Divider,
  Alert,
  Snackbar,
} from '@mui/material';
import {
  Menu as MenuIcon,
  AccountCircle,
  Notifications,
  Dashboard,
  Security,
  RequestPage,
  Settings,
  Logout,
  Lock,
} from '@mui/icons-material';
import { useNavigate, useLocation } from 'react-router-dom';
import axios from 'axios';

// Компоненты страниц
import DashboardPage from './pages/DashboardPage';
import RequestsPage from './pages/RequestsPage';
import ApprovalsPage from './pages/ApprovalsPage';
import SecretsPage from './pages/SecretsPage';
import UsersPage from './pages/UsersPage';
import SettingsPage from './pages/SettingsPage';
import LoginPage from './pages/LoginPage';

// Типы
interface User {
  id: number;
  username: string;
  email: string;
  full_name: string;
  role: string;
  department?: string;
  is_active: boolean;
}

interface Notification {
  id: number;
  title: string;
  message: string;
  notification_type: string;
  is_read: boolean;
  created_at: string;
}

const API_BASE_URL = 'http://localhost:8000';

const App: React.FC = () => {
  const navigate = useNavigate();
  const location = useLocation();
  
  // Состояние
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(localStorage.getItem('token'));
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [anchorEl, setAnchorEl] = useState<null | HTMLElement>(null);
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [snackbar, setSnackbar] = useState<{ open: boolean; message: string; severity: 'success' | 'error' | 'info' | 'warning' }>({
    open: false,
    message: '',
    severity: 'info',
  });

  // Настройка axios
  useEffect(() => {
    if (token) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
    } else {
      delete axios.defaults.headers.common['Authorization'];
    }
  }, [token]);

  // Загрузка пользователя при входе
  useEffect(() => {
    if (token) {
      loadUser();
      loadNotifications();
    }
  }, [token]);

  // Загрузка информации о пользователе
  const loadUser = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/auth/me`);
      setUser(response.data);
    } catch (error) {
      console.error('Ошибка загрузки пользователя:', error);
      logout();
    }
  };

  // Загрузка уведомлений
  const loadNotifications = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/notifications?unread_only=true`);
      setNotifications(response.data);
    } catch (error) {
      console.error('Ошибка загрузки уведомлений:', error);
    }
  };

  // Вход в систему
  const handleLogin = async (username: string, password: string) => {
    try {
      const response = await axios.post(`${API_BASE_URL}/auth/login`, {
        username,
        password,
      });
      
      const { access_token } = response.data;
      setToken(access_token);
      localStorage.setItem('token', access_token);
      
      showSnackbar('Успешный вход в систему', 'success');
      navigate('/dashboard');
    } catch (error: any) {
      const message = error.response?.data?.detail || 'Ошибка входа в систему';
      showSnackbar(message, 'error');
    }
  };

  // Выход из системы
  const logout = () => {
    setToken(null);
    setUser(null);
    localStorage.removeItem('token');
    navigate('/login');
    showSnackbar('Вы вышли из системы', 'info');
  };

  // Показ уведомления
  const showSnackbar = (message: string, severity: 'success' | 'error' | 'info' | 'warning') => {
    setSnackbar({ open: true, message, severity });
  };

  // Закрытие уведомления
  const handleCloseSnackbar = () => {
    setSnackbar({ ...snackbar, open: false });
  };

  // Открытие меню профиля
  const handleProfileMenuOpen = (event: React.MouseEvent<HTMLElement>) => {
    setAnchorEl(event.currentTarget);
  };

  // Закрытие меню профиля
  const handleProfileMenuClose = () => {
    setAnchorEl(null);
  };

  // Переключение боковой панели
  const toggleDrawer = () => {
    setDrawerOpen(!drawerOpen);
  };

  // Получение заголовка страницы
  const getPageTitle = () => {
    const path = location.pathname;
    switch (path) {
      case '/dashboard':
        return 'Панель управления';
      case '/requests':
        return 'Заявки на доступ';
      case '/approvals':
        return 'Согласования';
      case '/secrets':
        return 'Управление секретами';
      case '/users':
        return 'Пользователи';
      case '/settings':
        return 'Настройки';
      default:
        return 'KeyKeeper';
    }
  };

  // Проверка прав доступа
  const hasPermission = (requiredRole: string) => {
    if (!user) return false;
    return user.role === 'admin' || user.role === requiredRole;
  };

  // Если пользователь не авторизован, показываем страницу входа
  if (!token) {
    return <LoginPage onLogin={handleLogin} />;
  }

  // Если пользователь еще не загружен
  if (!user) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="100vh">
        <Typography>Загрузка...</Typography>
      </Box>
    );
  }

  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', minHeight: '100vh' }}>
      {/* Верхняя панель */}
      <AppBar position="static" sx={{ backgroundColor: '#1f538d' }}>
        <Toolbar>
          <IconButton
            edge="start"
            color="inherit"
            aria-label="menu"
            onClick={toggleDrawer}
            sx={{ mr: 2 }}
          >
            <MenuIcon />
          </IconButton>
          
          <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
            🔐 KeyKeeper - {getPageTitle()}
          </Typography>
          
          <IconButton color="inherit" onClick={loadNotifications}>
            <Badge badgeContent={notifications.length} color="error">
              <Notifications />
            </Badge>
          </IconButton>
          
          <IconButton
            size="large"
            edge="end"
            aria-label="account of current user"
            aria-controls="primary-search-account-menu"
            aria-haspopup="true"
            onClick={handleProfileMenuOpen}
            color="inherit"
          >
            <Avatar sx={{ width: 32, height: 32, bgcolor: 'secondary.main' }}>
              {user.full_name.charAt(0).toUpperCase()}
            </Avatar>
          </IconButton>
        </Toolbar>
      </AppBar>

      {/* Меню профиля */}
      <Menu
        anchorEl={anchorEl}
        anchorOrigin={{
          vertical: 'top',
          horizontal: 'right',
        }}
        keepMounted
        transformOrigin={{
          vertical: 'top',
          horizontal: 'right',
        }}
        open={Boolean(anchorEl)}
        onClose={handleProfileMenuClose}
      >
        <MenuItem onClick={handleProfileMenuClose}>
          <AccountCircle sx={{ mr: 1 }} />
          Профиль
        </MenuItem>
        <MenuItem onClick={logout}>
          <Logout sx={{ mr: 1 }} />
          Выход
        </MenuItem>
      </Menu>

      {/* Боковая панель */}
      <Drawer
        variant="temporary"
        open={drawerOpen}
        onClose={toggleDrawer}
        sx={{
          '& .MuiDrawer-paper': {
            width: 250,
            backgroundColor: '#1e1e1e',
            color: 'white',
          },
        }}
      >
        <Box sx={{ p: 2 }}>
          <Typography variant="h6" sx={{ mb: 2 }}>
            KeyKeeper
          </Typography>
          <Typography variant="body2" color="text.secondary">
            {user.full_name} ({user.role})
          </Typography>
        </Box>
        
        <Divider sx={{ backgroundColor: '#333' }} />
        
        <List>
          <ListItem button onClick={() => { navigate('/dashboard'); toggleDrawer(); }}>
            <ListItemIcon>
              <Dashboard sx={{ color: 'white' }} />
            </ListItemIcon>
            <ListItemText primary="Панель управления" />
          </ListItem>
          
          <ListItem button onClick={() => { navigate('/requests'); toggleDrawer(); }}>
            <ListItemIcon>
              <RequestPage sx={{ color: 'white' }} />
            </ListItemIcon>
            <ListItemText primary="Заявки на доступ" />
          </ListItem>
          
          {(hasPermission('manager') || hasPermission('security') || hasPermission('admin')) && (
            <ListItem button onClick={() => { navigate('/approvals'); toggleDrawer(); }}>
              <ListItemIcon>
                <Security sx={{ color: 'white' }} />
              </ListItemIcon>
              <ListItemText primary="Согласования" />
            </ListItem>
          )}
          
          {hasPermission('admin') && (
            <ListItem button onClick={() => { navigate('/secrets'); toggleDrawer(); }}>
              <ListItemIcon>
                <Lock sx={{ color: 'white' }} />
              </ListItemIcon>
              <ListItemText primary="Управление секретами" />
            </ListItem>
          )}
          
          {hasPermission('admin') && (
            <ListItem button onClick={() => { navigate('/users'); toggleDrawer(); }}>
              <ListItemIcon>
                <AccountCircle sx={{ color: 'white' }} />
              </ListItemIcon>
              <ListItemText primary="Пользователи" />
            </ListItem>
          )}
          
          <ListItem button onClick={() => { navigate('/settings'); toggleDrawer(); }}>
            <ListItemIcon>
              <Settings sx={{ color: 'white' }} />
            </ListItemIcon>
            <ListItemText primary="Настройки" />
          </ListItem>
        </List>
      </Drawer>

      {/* Основной контент */}
      <Container maxWidth="xl" sx={{ flexGrow: 1, py: 3 }}>
        {location.pathname === '/dashboard' && <DashboardPage user={user} />}
        {location.pathname === '/requests' && <RequestsPage user={user} />}
        {location.pathname === '/approvals' && <ApprovalsPage user={user} />}
        {location.pathname === '/secrets' && <SecretsPage user={user} />}
        {location.pathname === '/users' && <UsersPage user={user} />}
        {location.pathname === '/settings' && <SettingsPage user={user} />}
      </Container>

      {/* Уведомления */}
      <Snackbar
        open={snackbar.open}
        autoHideDuration={6000}
        onClose={handleCloseSnackbar}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'right' }}
      >
        <Alert onClose={handleCloseSnackbar} severity={snackbar.severity} sx={{ width: '100%' }}>
          {snackbar.message}
        </Alert>
      </Snackbar>
    </Box>
  );
};

export default App;

