import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  ScrollView,
  StyleSheet,
  TouchableOpacity,
  ActivityIndicator,
  Alert,
} from 'react-native';
import { Article, AudioFile, audioAPI, userAPI } from '../services/api';
import AudioPlayer from '../components/AudioPlayer';

export default function ArticleDetailScreen({ route, navigation }: any) {
  const { article }: { article: Article } = route.params;
  const [audio, setAudio] = useState<AudioFile | null>(null);
  const [loading, setLoading] = useState(false);
  const [generating, setGenerating] = useState(false);

  useEffect(() => {
    loadAudio();
  }, []);

  const loadAudio = async () => {
    try {
      setLoading(true);
      const audioData = await audioAPI.getArticleAudio(article.id);
      if (audioData) {
        setAudio(audioData);
      }
    } catch (error) {
      console.error('Error loading audio:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleGenerateAudio = async () => {
    try {
      setGenerating(true);
      await audioAPI.generateAudio(article.id, 'alloy', true);
      Alert.alert(
        'Audio Generation Started',
        'Audio is being generated. Please check back in a few moments.',
        [
          {
            text: 'OK',
            onPress: () => {
              setTimeout(() => loadAudio(), 5000);
            },
          },
        ]
      );
    } catch (error) {
      Alert.alert('Error', 'Failed to generate audio');
    } finally {
      setGenerating(false);
    }
  };

  return (
    <ScrollView style={styles.container}>
      <View style={styles.content}>
        {article.topic && (
          <View style={styles.topicBadge}>
            <Text style={styles.topicText}>{article.topic}</Text>
          </View>
        )}
        
        <Text style={styles.title}>{article.title}</Text>
        
        {article.summary && (
          <Text style={styles.summary}>{article.summary}</Text>
        )}
        
        {article.full_text && (
          <Text style={styles.fullText}>{article.full_text}</Text>
        )}

        {loading ? (
          <ActivityIndicator size="large" color="#0ea5e9" style={styles.loader} />
        ) : audio ? (
          <AudioPlayer article={article} audio={audio} />
        ) : (
          <TouchableOpacity
            style={styles.generateButton}
            onPress={handleGenerateAudio}
            disabled={generating}
          >
            {generating ? (
              <ActivityIndicator color="#fff" />
            ) : (
              <Text style={styles.generateButtonText}>Generate Audio</Text>
            )}
          </TouchableOpacity>
        )}
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  content: {
    padding: 16,
  },
  topicBadge: {
    alignSelf: 'flex-start',
    backgroundColor: '#e0f2fe',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 16,
    marginBottom: 12,
  },
  topicText: {
    fontSize: 12,
    fontWeight: '600',
    color: '#0ea5e9',
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 16,
  },
  summary: {
    fontSize: 16,
    color: '#666',
    lineHeight: 24,
    marginBottom: 16,
  },
  fullText: {
    fontSize: 14,
    color: '#444',
    lineHeight: 22,
    marginBottom: 24,
  },
  loader: {
    marginVertical: 40,
  },
  generateButton: {
    backgroundColor: '#0ea5e9',
    borderRadius: 8,
    padding: 16,
    alignItems: 'center',
    marginTop: 24,
  },
  generateButtonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
  },
});

