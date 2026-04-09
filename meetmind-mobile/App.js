import React, { useState, useEffect, useRef } from 'react';
import {
  StyleSheet,
  Text,
  View,
  TouchableOpacity,
  ScrollView,
  TextInput,
  Animated,
  ActivityIndicator,
  SafeAreaView,
  StatusBar
} from 'react-native';
import { Audio } from 'expo-av';
import { Feather } from '@expo/vector-icons';
import axios from 'axios';

export default function App() {
  const [recording, setRecording] = useState();
  const [isProcessing, setIsProcessing] = useState(false);
  const [report, setReport] = useState('');
  const [transcript, setTranscript] = useState('');
  const [serverIp, setServerIp] = useState('192.168.1.100'); // Default or placeholder
  
  const pulseAnim = useRef(new Animated.Value(1)).current;

  // Pulse animation for recording button
  useEffect(() => {
    let anim;
    if (recording) {
      anim = Animated.loop(
        Animated.sequence([
          Animated.timing(pulseAnim, {
            toValue: 1.2,
            duration: 800,
            useNativeDriver: true,
          }),
          Animated.timing(pulseAnim, {
            toValue: 1,
            duration: 800,
            useNativeDriver: true,
          })
        ])
      );
      anim.start();
    } else {
      pulseAnim.setValue(1);
    }
    return () => { if (anim) anim.stop(); }
  }, [recording]);

  async function startRecording() {
    try {
      console.log('Requesting permissions..');
      await Audio.requestPermissionsAsync();
      await Audio.setAudioModeAsync({
        allowsRecordingIOS: true,
        playsInSilentModeIOS: true,
      });

      console.log('Starting recording..');
      const { recording } = await Audio.Recording.createAsync(
        Audio.RecordingOptionsPresets.HIGH_QUALITY
      );
      setRecording(recording);
      setReport('');
      setTranscript('');
    } catch (err) {
      console.error('Failed to start recording', err);
    }
  }

  async function stopRecording() {
    console.log('Stopping recording..');
    setRecording(undefined);
    await recording.stopAndUnloadAsync();
    await Audio.setAudioModeAsync({
      allowsRecordingIOS: false,
    });
    
    const uri = recording.getURI();
    console.log('Recording stopped and stored at', uri);
    
    uploadAudio(uri);
  }

  async function uploadAudio(uri) {
    setIsProcessing(true);
    let formData = new FormData();
    formData.append('file', {
      uri: uri,
      name: 'recording.m4a',
      type: 'audio/m4a'
    });

    try {
      const response = await axios.post(`http://${serverIp}:8000/api/upload-audio`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      
      console.log(response.data);
      if (response.data.status === 'success') {
        setReport(response.data.report);
        setTranscript(response.data.transcript);
      } else {
        setReport('Error: ' + response.data.error);
      }
    } catch (error) {
      console.error(error);
      setReport('Network Request Failed. Make sure server IP is correct and server is running.');
    } finally {
      setIsProcessing(false);
    }
  }

  return (
    <SafeAreaView style={styles.container}>
      <StatusBar barStyle="light-content" backgroundColor="#0a0a0c" />
      
      <View style={styles.header}>
        <Text style={styles.title}>MeetMind</Text>
        <Text style={styles.subtitle}>AI Meeting Assistant</Text>
      </View>

      <View style={styles.configContainer}>
        <Feather name="server" size={16} color="#aaa" />
        <TextInput 
          style={styles.input}
          onChangeText={setServerIp}
          value={serverIp}
          placeholder="Server IP (e.g. 192.168.1.5)"
          placeholderTextColor="#666"
        />
      </View>

      <ScrollView style={styles.contentContainer} contentContainerStyle={styles.contentScroll}>
        {isProcessing ? (
          <View style={styles.loadingContainer}>
            <ActivityIndicator size="large" color="#4facfe" />
            <Text style={styles.loadingText}>Transcribing & Analyzing...</Text>
            <Text style={styles.loadingSubtext}>This may take a moment</Text>
          </View>
        ) : report ? (
          <View style={styles.reportContainer}>
            <Text style={styles.sectionTitle}>Transcript snippet:</Text>
            <Text style={styles.transcriptText} numberOfLines={3}>{transcript}</Text>
            
            <View style={styles.divider} />
            
            <Text style={styles.sectionTitle}>Agent Report:</Text>
            <Text style={styles.reportText}>{report}</Text>
          </View>
        ) : (
          <View style={styles.placeholderContainer}>
            <Feather name="mic" size={48} color="#333" />
            <Text style={styles.placeholderText}>Tap record below to capture your meeting. MeetMind will automatically extract actionable tasks.</Text>
          </View>
        )}
      </ScrollView>

      <View style={styles.footer}>
        <Animated.View style={[styles.recordButtonWrapper, { transform: [{ scale: pulseAnim }] }]}>
          <TouchableOpacity 
            style={[styles.recordButton, recording ? styles.recordButtonActive : null]}
            onPress={recording ? stopRecording : startRecording}
            activeOpacity={0.8}
          >
            <Feather 
              name={recording ? "square" : "mic"} 
              size={32} 
              color="#fff" 
            />
          </TouchableOpacity>
        </Animated.View>
        <Text style={styles.statusText}>
          {recording ? 'Tap to Stop' : 'Tap to Record'}
        </Text>
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0a0a0c',
  },
  header: {
    paddingHorizontal: 24,
    paddingTop: 60,
    paddingBottom: 20,
    alignItems: 'center',
  },
  title: {
    fontSize: 32,
    fontWeight: '800',
    color: '#ffffff',
    letterSpacing: 1,
  },
  subtitle: {
    fontSize: 14,
    color: '#4facfe',
    fontWeight: '600',
    marginTop: 4,
    textTransform: 'uppercase',
    letterSpacing: 2,
  },
  configContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#1a1a1f',
    marginHorizontal: 24,
    borderRadius: 12,
    paddingHorizontal: 16,
    paddingVertical: 12,
    marginBottom: 20,
    borderWidth: 1,
    borderColor: '#2a2a30',
  },
  input: {
    flex: 1,
    color: '#fff',
    marginLeft: 12,
    fontSize: 14,
  },
  contentContainer: {
    flex: 1,
    marginBottom: 20,
  },
  contentScroll: {
    paddingHorizontal: 24,
    paddingBottom: 40,
    flexGrow: 1,
  },
  placeholderContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 32,
    marginTop: 40,
  },
  placeholderText: {
    color: '#666',
    textAlign: 'center',
    marginTop: 20,
    fontSize: 16,
    lineHeight: 24,
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    marginTop: 60,
  },
  loadingText: {
    color: '#fff',
    fontSize: 18,
    fontWeight: '600',
    marginTop: 24,
  },
  loadingSubtext: {
    color: '#888',
    fontSize: 14,
    marginTop: 8,
  },
  reportContainer: {
    backgroundColor: '#16161a',
    borderRadius: 20,
    padding: 24,
    borderWidth: 1,
    borderColor: '#2c2c35',
  },
  sectionTitle: {
    color: '#fff',
    fontSize: 14,
    fontWeight: 'bold',
    textTransform: 'uppercase',
    letterSpacing: 1,
    marginBottom: 12,
    borderLeftWidth: 3,
    borderLeftColor: '#4facfe',
    paddingLeft: 8,
  },
  transcriptText: {
    color: '#aaa',
    fontSize: 15,
    lineHeight: 22,
    fontStyle: 'italic',
  },
  divider: {
    height: 1,
    backgroundColor: '#2c2c35',
    marginVertical: 20,
  },
  reportText: {
    color: '#e0e0e0',
    fontSize: 16,
    lineHeight: 26,
  },
  footer: {
    paddingBottom: 40,
    alignItems: 'center',
  },
  recordButtonWrapper: {
    width: 80,
    height: 80,
    borderRadius: 40,
    backgroundColor: 'rgba(79, 172, 254, 0.15)',
    justifyContent: 'center',
    alignItems: 'center',
  },
  recordButton: {
    width: 64,
    height: 64,
    borderRadius: 32,
    backgroundColor: '#4facfe',
    justifyContent: 'center',
    alignItems: 'center',
    shadowColor: '#4facfe',
    shadowOffset: { width: 0, height: 8 },
    shadowOpacity: 0.5,
    shadowRadius: 16,
    elevation: 8,
  },
  recordButtonActive: {
    backgroundColor: '#ff4b4b',
    shadowColor: '#ff4b4b',
  },
  statusText: {
    color: '#888',
    marginTop: 16,
    fontSize: 14,
    fontWeight: '500',
  }
});
