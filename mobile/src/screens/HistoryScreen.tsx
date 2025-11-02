import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  FlatList,
  StyleSheet,
  TouchableOpacity,
  ActivityIndicator,
} from 'react-native';
import { userAPI } from '../services/api';

interface HistoryItem {
  id: number;
  article_id: number;
  progress: number;
  liked: boolean;
  completed: boolean;
  article: {
    id: number;
    title: string;
    url: string;
    topic?: string;
  };
}

export default function HistoryScreen() {
  const [history, setHistory] = useState<HistoryItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadHistory();
  }, []);

  const loadHistory = async () => {
    try {
      setLoading(true);
      const data = await userAPI.getHistory({ limit: 50 });
      setHistory(data);
    } catch (error) {
      console.error('Error loading history:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleToggleLike = async (articleId: number, currentLike: boolean) => {
    try {
      await userAPI.toggleLike(articleId, !currentLike);
      loadHistory();
    } catch (error) {
      console.error('Error toggling like:', error);
    }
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
      <FlatList
        data={history}
        renderItem={({ item }) => (
          <View style={styles.card}>
            <Text style={styles.title}>{item.article.title}</Text>
            {item.article.topic && (
              <Text style={styles.topic}>{item.article.topic}</Text>
            )}
            <View style={styles.progressContainer}>
              <View style={styles.progressBar}>
                <View
                  style={[
                    styles.progressFill,
                    { width: `${item.progress * 100}%` },
                  ]}
                />
              </View>
              <Text style={styles.progressText}>
                {Math.round(item.progress * 100)}%
              </Text>
            </View>
            <View style={styles.footer}>
              <TouchableOpacity
                onPress={() => handleToggleLike(item.article.id, item.liked)}
              >
                <Text style={[styles.likeButton, item.liked && styles.liked]}>
                  {item.liked ? '❤️' : '🤍'} Like
                </Text>
              </TouchableOpacity>
              {item.completed && (
                <Text style={styles.completed}>✓ Completed</Text>
              )}
            </View>
          </View>
        )}
        keyExtractor={(item) => item.id.toString()}
        ListEmptyComponent={
          <View style={styles.empty}>
            <Text style={styles.emptyText}>No listening history yet</Text>
          </View>
        }
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  center: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  card: {
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 16,
    marginHorizontal: 16,
    marginVertical: 8,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  title: {
    fontSize: 18,
    fontWeight: '600',
    color: '#333',
    marginBottom: 8,
  },
  topic: {
    fontSize: 12,
    color: '#0ea5e9',
    marginBottom: 12,
  },
  progressContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 12,
  },
  progressBar: {
    flex: 1,
    height: 8,
    backgroundColor: '#e0e0e0',
    borderRadius: 4,
    marginRight: 12,
    overflow: 'hidden',
  },
  progressFill: {
    height: '100%',
    backgroundColor: '#0ea5e9',
  },
  progressText: {
    fontSize: 12,
    color: '#666',
    minWidth: 40,
  },
  footer: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  likeButton: {
    fontSize: 14,
    color: '#666',
  },
  liked: {
    color: '#ef4444',
  },
  completed: {
    fontSize: 12,
    color: '#22c55e',
    fontWeight: '600',
  },
  empty: {
    padding: 40,
    alignItems: 'center',
  },
  emptyText: {
    fontSize: 16,
    color: '#666',
  },
});

