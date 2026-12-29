package com.watabou.noosa;

import java.util.*;
import java.util.concurrent.ConcurrentHashMap;

//교착(두 스레드가 서로의 자물쇠를 기다리며 영영 멈추는 것)이 날 수 있는 자리 찾기 — 봇에만 들어감 (runfz.sh가 자물쇠를 잡는 메서드 첫머리에 LockProbe.at을 끼워 넣음)
//그리는 스레드가 A를 쥔 채 B를 잡고, 차례 스레드가 B를 쥔 채 A를 잡는 짝이 있으면 언젠가 멈춤. 실제로 멈추지 않아도 잡아냄
public class LockProbe {
	public static abstract class Source { public abstract void held( ArrayList<String> out, Object self ); public abstract String group( Object g ); public abstract int who(); }   //who: 0 그리기, 1 차례, -1 그 밖
	public static volatile Source src;
	public static final ConcurrentHashMap<String, String>[] edges = new ConcurrentHashMap[]{ new ConcurrentHashMap<String, String>(), new ConcurrentHashMap<String, String>() };
	private static final ThreadLocal<ArrayList<String>> buf = new ThreadLocal<ArrayList<String>>(){ @Override protected ArrayList<String> initialValue(){ return new ArrayList<String>(); } };
	private static final ThreadLocal<int[]> busy = new ThreadLocal<int[]>(){ @Override protected int[] initialValue(){ return new int[1]; } };
	public static void group( Object g ){ Source s = src; if (s != null) at( s.group( g ), g ); }
	public static void at( String name, Object self ){
		Source s = src; if (s == null) return; int w = s.who(); if (w < 0) return; int[] b = busy.get(); if (b[0] > 0) return; b[0]++;
		try { ArrayList<String> h = buf.get(); h.clear(); s.held( h, self ); for (int i = 0; i < h.size(); i++){ String a = h.get( i ); if (a.equals( name )) continue; String k = a + ">" + name; if (!edges[w].containsKey( k )){ StringBuilder t = new StringBuilder(); int n = 0; for (StackTraceElement e : Thread.currentThread().getStackTrace()){ String c = e.getClassName(); if (c.contains( "LockProbe" ) || c.startsWith( "java." )) continue; t.append( "\n        " ).append( c.replaceAll( ".*\\.", "" ) ).append( "." ).append( e.getMethodName() ).append( ":" ).append( e.getLineNumber() ); if (++n >= 14) break; } edges[w].put( k, t.toString() ); } }
		} catch (Throwable t){ } finally { b[0]--; } }
	//자기 차례에 쓰러진 것이 누구 손에 쓰러졌는지 ('멈춤 풀림'을 찾을 때 봄)
	public static volatile String death = "";
	public static void died( Object who, Object cur ){ if (who != cur) return; StringBuilder t = new StringBuilder( who.getClass().getSimpleName() + " (" + Thread.currentThread().getName() + ")" ); int n = 0; for (StackTraceElement e : Thread.currentThread().getStackTrace()){ String c = e.getClassName(); if (c.contains( "LockProbe" ) || c.startsWith( "java." )) continue; t.append( "\n        " ).append( c.replaceAll( ".*\\.", "" ) ).append( "." ).append( e.getMethodName() ).append( ":" ).append( e.getLineNumber() ); if (++n >= 22) break; } death = t.toString(); }
	public static ArrayList<String> report(){ ArrayList<String> r = new ArrayList<>(); for (Map.Entry<String, String> e : edges[1].entrySet()){ String[] p = e.getKey().split( ">" ); String o = edges[0].get( p[1] + ">" + p[0] ); if (o != null) r.add( p[0] + " ↔ " + p[1] + "\n   차례 스레드: " + p[0] + "을 쥐고 " + p[1] + e.getValue() + "\n   그리는 스레드: " + p[1] + "을 쥐고 " + p[0] + o ); } return r; }
}
