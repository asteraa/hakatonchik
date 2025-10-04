import React, { useState } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  TextField,
  Button,
  Alert,
  Container,
  Paper,
} from '@mui/material';
import { Lock } from '@mui/icons-material';

interface LoginPageProps {
  onLogin: (username: string, password: string) => void;
}

const LoginPage: React.FC<LoginPageProps> = ({ onLogin }) => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!username || !password) {
      setError('Введите имя пользователя и пароль');
      return;
    }

    setLoading(true);
    setError('');
    
    try {
      await onLogin(username, password);
    } catch (err) {
      setError('Ошибка входа в систему');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Container component="main" maxWidth="sm">
      <Box
        sx={{
          marginTop: 8,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
        }}
      >
        <Paper elevation={3} sx={{ padding: 4, width: '100%' }}>
          <Box
            sx={{
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
            }}
          >
            <Lock sx={{ fontSize: 40, color: '#1f538d', mb: 2 }} />
            <Typography component="h1" variant="h4" gutterBottom>
              🔐 KeyKeeper
            </Typography>
            <Typography variant="h6" color="textSecondary" gutterBottom>
              Система управления корпоративными секретами
            </Typography>
            
            <Box component="form" onSubmit={handleSubmit} sx={{ mt: 3, width: '100%' }}>
              {error && (
                <Alert severity="error" sx={{ mb: 2 }}>
                  {error}
                </Alert>
              )}
              
              <TextField
                margin="normal"
                required
                fullWidth
                id="username"
                label="Имя пользователя"
                name="username"
                autoComplete="username"
                autoFocus
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                disabled={loading}
              />
              
              <TextField
                margin="normal"
                required
                fullWidth
                name="password"
                label="Пароль"
                type="password"
                id="password"
                autoComplete="current-password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                disabled={loading}
              />
              
              <Button
                type="submit"
                fullWidth
                variant="contained"
                sx={{ mt: 3, mb: 2, py: 1.5 }}
                disabled={loading}
              >
                {loading ? 'Вход...' : 'Войти'}
              </Button>
              
              <Box sx={{ mt: 3 }}>
                <Typography variant="body2" color="textSecondary" align="center">
                  Тестовые пользователи:
                </Typography>
                <Typography variant="body2" color="textSecondary" align="center">
                  • user1 / password123
                </Typography>
                <Typography variant="body2" color="textSecondary" align="center">
                  • manager1 / password123
                </Typography>
                <Typography variant="body2" color="textSecondary" align="center">
                  • admin / password123
                </Typography>
              </Box>
            </Box>
          </Box>
        </Paper>
      </Box>
    </Container>
  );
};

export default LoginPage;

