import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  FlatList,
  StyleSheet,
  TouchableOpacity,
  TextInput,
  Alert,
  ActivityIndicator,
} from 'react-native';
import { sourcesAPI, Source } from '../services/api';

export default function SourcesScreen() {
  const [sources, setSources] = useState<Source[]>([]);
  const [loading, setLoading] = useState(true);
  const [showAddForm, setShowAddForm] = useState(false);
  const [formData, setFormData] = useState({
    name: '',
    url: '',
    rss_link: '',
    language: 'en',
  });

  useEffect(() => {
    loadSources();
  }, []);

  const loadSources = async () => {
    try {
      setLoading(true);
      const data = await sourcesAPI.getAll();
      setSources(data);
    } catch (error) {
      console.error('Error loading sources:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleAddSource = async () => {
    if (!formData.name || !formData.url) {
      Alert.alert('Error', 'Please fill in name and URL');
      return;
    }

    try {
      await sourcesAPI.create(formData);
      setShowAddForm(false);
      setFormData({ name: '', url: '', rss_link: '', language: 'en' });
      loadSources();
    } catch (error) {
      Alert.alert('Error', 'Failed to add source');
    }
  };

  const handleDelete = async (id: number) => {
    Alert.alert('Delete Source', 'Are you sure?', [
      { text: 'Cancel', style: 'cancel' },
      {
        text: 'Delete',
        style: 'destructive',
        onPress: async () => {
          try {
            await sourcesAPI.delete(id);
            loadSources();
          } catch (error) {
            Alert.alert('Error', 'Failed to delete source');
          }
        },
      },
    ]);
  };

  if (loading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" color="#0ea5e9" />
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <TouchableOpacity
        style={styles.addButton}
        onPress={() => setShowAddForm(!showAddForm)}
      >
        <Text style={styles.addButtonText}>
          {showAddForm ? 'Cancel' : '+ Add Source'}
        </Text>
      </TouchableOpacity>

      {showAddForm && (
        <View style={styles.form}>
          <TextInput
            style={styles.input}
            placeholder="Name"
            value={formData.name}
            onChangeText={(text) => setFormData({ ...formData, name: text })}
          />
          <TextInput
            style={styles.input}
            placeholder="URL"
            value={formData.url}
            onChangeText={(text) => setFormData({ ...formData, url: text })}
            keyboardType="url"
          />
          <TextInput
            style={styles.input}
            placeholder="RSS URL (optional)"
            value={formData.rss_link}
            onChangeText={(text) => setFormData({ ...formData, rss_link: text })}
            keyboardType="url"
          />
          <TouchableOpacity style={styles.submitButton} onPress={handleAddSource}>
            <Text style={styles.submitButtonText}>Add Source</Text>
          </TouchableOpacity>
        </View>
      )}

      <FlatList
        data={sources}
        renderItem={({ item }) => (
          <View style={styles.sourceCard}>
            <Text style={styles.sourceName}>{item.name}</Text>
            <Text style={styles.sourceUrl}>{item.url}</Text>
            {!item.is_default && (
              <TouchableOpacity
                style={styles.deleteButton}
                onPress={() => handleDelete(item.id)}
              >
                <Text style={styles.deleteButtonText}>Delete</Text>
              </TouchableOpacity>
            )}
          </View>
        )}
        keyExtractor={(item) => item.id.toString()}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
    padding: 16,
  },
  center: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  addButton: {
    backgroundColor: '#0ea5e9',
    borderRadius: 8,
    padding: 12,
    alignItems: 'center',
    marginBottom: 16,
  },
  addButtonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
  },
  form: {
    backgroundColor: '#fff',
    borderRadius: 8,
    padding: 16,
    marginBottom: 16,
  },
  input: {
    backgroundColor: '#f5f5f5',
    borderRadius: 8,
    padding: 12,
    marginBottom: 12,
    fontSize: 16,
  },
  submitButton: {
    backgroundColor: '#0ea5e9',
    borderRadius: 8,
    padding: 12,
    alignItems: 'center',
  },
  submitButtonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
  },
  sourceCard: {
    backgroundColor: '#fff',
    borderRadius: 8,
    padding: 16,
    marginBottom: 12,
  },
  sourceName: {
    fontSize: 18,
    fontWeight: '600',
    color: '#333',
    marginBottom: 4,
  },
  sourceUrl: {
    fontSize: 14,
    color: '#666',
    marginBottom: 8,
  },
  deleteButton: {
    alignSelf: 'flex-start',
  },
  deleteButtonText: {
    color: '#ef4444',
    fontSize: 14,
  },
});

