import React from 'react';
import { View, Text, TouchableOpacity, StyleSheet } from 'react-native';
import { Article } from '../services/api';

interface ArticleCardProps {
  article: Article;
  onPress: () => void;
}

export default function ArticleCard({ article, onPress }: ArticleCardProps) {
  const formatDate = (dateString?: string) => {
    if (!dateString) return '';
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
    });
  };

  return (
    <TouchableOpacity style={styles.card} onPress={onPress} activeOpacity={0.7}>
      <View style={styles.header}>
        {article.topic && (
          <View style={styles.topicBadge}>
            <Text style={styles.topicText}>{article.topic}</Text>
          </View>
        )}
        <Text style={styles.date}>{formatDate(article.published_at)}</Text>
      </View>

      <Text style={styles.title} numberOfLines={2}>
        {article.title}
      </Text>

      {article.summary && (
        <Text style={styles.summary} numberOfLines={3}>
          {article.summary}
        </Text>
      )}

      <View style={styles.footer}>
        <Text style={styles.playButton}>▶ Listen</Text>
      </View>
    </TouchableOpacity>
  );
}

const styles = StyleSheet.create({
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
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  topicBadge: {
    backgroundColor: '#e0f2fe',
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 12,
  },
  topicText: {
    fontSize: 12,
    fontWeight: '600',
    color: '#0ea5e9',
  },
  date: {
    fontSize: 12,
    color: '#999',
  },
  title: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 8,
  },
  summary: {
    fontSize: 14,
    color: '#666',
    marginBottom: 12,
    lineHeight: 20,
  },
  footer: {
    flexDirection: 'row',
    justifyContent: 'flex-start',
  },
  playButton: {
    fontSize: 14,
    fontWeight: '600',
    color: '#0ea5e9',
  },
});
