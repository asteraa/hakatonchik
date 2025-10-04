import React, { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Button,
  TextField,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Alert,
  CircularProgress,
  List,
  ListItem,
  ListItemText,
  ListItemSecondaryAction,
  IconButton,
  Chip,
} from '@mui/material';
import {
  Add,
  Refresh,
  Visibility,
  Edit,
  Delete,
  Lock,
} from '@mui/icons-material';
import axios from 'axios';

interface User {
  id: number;
  username: string;
  email: string;
  full_name: string;
  role: string;
  department?: string;
  is_active: boolean;
}

interface Secret {
  name: string;
  type: string;
  description?: string;
  last_updated?: string;
}

const API_BASE_URL = 'http://localhost:8000';

interface SecretsPageProps {
  user: User;
}

const SecretsPage: React.FC<SecretsPageProps> = ({ user }) => {
  const [secrets, setSecrets] = useState<Secret[]>([]);
  const [loading, setLoading] = useState(true);
  const [createSecretOpen, setCreateSecretOpen] = useState(false);
  const [viewSecretOpen, setViewSecretOpen] = useState(false);
  const [selectedSecret, setSelectedSecret] = useState<Secret | null>(null);
  const [secretData, setSecretData] = useState<any>(null);
  const [newSecret, setNewSecret] = useState({
    name: '',
    type: '',
    description: '',
    data: '',
  });

  useEffect(() => {
    loadSecrets();
  }, []);

  const loadSecrets = async () => {
    try {
      setLoading(true);
      const response = await axios.get(`${API_BASE_URL}/secrets`);
      const secretNames = response.data.secrets || [];
      
      // Преобразуем имена секретов в объекты
      const secretsList = secretNames.map((name: string) => ({
        name,
        type: 'Unknown',
        description: `Секрет ${name}`,
      }));
      
      setSecrets(secretsList);
    } catch (error) {
      console.error('Ошибка загрузки секретов:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleViewSecret = async (secret: Secret) => {
    try {
      const response = await axios.get(`${API_BASE_URL}/secrets/${secret.name}`);
      setSecretData(response.data.secret);
      setSelectedSecret(secret);
      setViewSecretOpen(true);
    } catch (error) {
      console.error('Ошибка получения секрета:', error);
    }
  };

  const handleCreateSecret = async () => {
    try {
      // Парсим данные секрета
      const secretData = JSON.parse(newSecret.data);
      
      await axios.post(`${API_BASE_URL}/secrets/${newSecret.name}`, {
        data: secretData,
      });
      
      setCreateSecretOpen(false);
      setNewSecret({
        name: '',
        type: '',
        description: '',
        data: '',
      });
      loadSecrets();
    } catch (error) {
      console.error('Ошибка создания секрета:', error);
    }
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <CircularProgress />
      </Box>
    );
  }

  return (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" sx={{ mb: 3 }}>
        <Typography variant="h4">
          Управление секретами
        </Typography>
        <Box>
          <Button
            variant="outlined"
            startIcon={<Refresh />}
            onClick={loadSecrets}
            sx={{ mr: 2 }}
          >
            Обновить
          </Button>
          <Button
            variant="contained"
            startIcon={<Add />}
            onClick={() => setCreateSecretOpen(true)}
          >
            Создать секрет
          </Button>
        </Box>
      </Box>

      {secrets.length === 0 ? (
        <Card>
          <CardContent>
            <Alert severity="info">
              Секреты не найдены
            </Alert>
          </CardContent>
        </Card>
      ) : (
        <Card>
          <CardContent>
            <Typography variant="h6" sx={{ mb: 2 }}>
              Доступные секреты
            </Typography>
            <List>
              {secrets.map((secret, index) => (
                <ListItem key={index} divider={index < secrets.length - 1}>
                  <ListItemText
                    primary={
                      <Box display="flex" alignItems="center">
                        <Lock sx={{ mr: 1, fontSize: 20 }} />
                        <Typography variant="subtitle1" fontWeight="bold">
                          {secret.name}
                        </Typography>
                      </Box>
                    }
                    secondary={
                      <Box>
                        <Typography variant="body2" color="textSecondary">
                          {secret.description}
                        </Typography>
                        <Chip label={secret.type} size="small" sx={{ mt: 1 }} />
                      </Box>
                    }
                  />
                  <ListItemSecondaryAction>
                    <IconButton
                      onClick={() => handleViewSecret(secret)}
                      color="primary"
                    >
                      <Visibility />
                    </IconButton>
                  </ListItemSecondaryAction>
                </ListItem>
              ))}
            </List>
          </CardContent>
        </Card>
      )}

      {/* Диалог создания секрета */}
      <Dialog open={createSecretOpen} onClose={() => setCreateSecretOpen(false)} maxWidth="md" fullWidth>
        <DialogTitle>Создать новый секрет</DialogTitle>
        <DialogContent>
          <Box sx={{ pt: 1 }}>
            <TextField
              fullWidth
              label="Название секрета"
              value={newSecret.name}
              onChange={(e) => setNewSecret({ ...newSecret, name: e.target.value })}
              sx={{ mb: 2 }}
            />
            
            <TextField
              fullWidth
              label="Тип секрета"
              value={newSecret.type}
              onChange={(e) => setNewSecret({ ...newSecret, type: e.target.value })}
              sx={{ mb: 2 }}
            />
            
            <TextField
              fullWidth
              label="Описание"
              value={newSecret.description}
              onChange={(e) => setNewSecret({ ...newSecret, description: e.target.value })}
              sx={{ mb: 2 }}
            />
            
            <TextField
              fullWidth
              label="Данные секрета (JSON)"
              multiline
              rows={6}
              value={newSecret.data}
              onChange={(e) => setNewSecret({ ...newSecret, data: e.target.value })}
              placeholder='{"username": "admin", "password": "secret123", "host": "localhost"}'
              sx={{ mb: 2 }}
            />
            
            <Alert severity="info" sx={{ mb: 2 }}>
              Введите данные секрета в формате JSON. Например: {"username": "admin", "password": "secret123"}
            </Alert>
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setCreateSecretOpen(false)}>Отмена</Button>
          <Button onClick={handleCreateSecret} variant="contained">
            Создать секрет
          </Button>
        </DialogActions>
      </Dialog>

      {/* Диалог просмотра секрета */}
      <Dialog open={viewSecretOpen} onClose={() => setViewSecretOpen(false)} maxWidth="md" fullWidth>
        <DialogTitle>
          Секрет: {selectedSecret?.name}
        </DialogTitle>
        <DialogContent>
          {secretData && (
            <Box sx={{ pt: 1 }}>
              <Alert severity="warning" sx={{ mb: 2 }}>
                ⚠️ Секрет будет скрыт через 30 секунд
              </Alert>
              
              <Box sx={{ p: 2, backgroundColor: '#1e1e1e', borderRadius: 1 }}>
                <pre style={{ margin: 0, color: 'white', fontSize: '14px' }}>
                  {JSON.stringify(secretData, null, 2)}
                </pre>
              </Box>
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setViewSecretOpen(false)}>Закрыть</Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default SecretsPage;

