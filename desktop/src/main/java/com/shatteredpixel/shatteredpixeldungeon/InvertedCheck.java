package com.shatteredpixel.shatteredpixeldungeon;

import com.badlogic.gdx.*;
import com.badlogic.gdx.backends.headless.*;
import com.badlogic.gdx.graphics.*;
import com.shatteredpixel.shatteredpixeldungeon.actors.*;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.*;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.*;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.*;
import com.shatteredpixel.shatteredpixeldungeon.levels.*;
import com.shatteredpixel.shatteredpixeldungeon.levels.features.LevelTransition;
import com.watabou.noosa.Game;
import com.watabou.utils.*;
import java.lang.reflect.*;
import java.util.*;

public class InvertedCheck {
	static int bad = 0;
	static void fail( String s ){ bad++; if (bad < 80) System.out.println( "BAD " + s ); }

	public static void main( String[] a ) throws Exception {
		new HeadlessApplication( new ApplicationAdapter(){} );
		InvocationHandler h = new InvocationHandler(){
			public Object invoke( Object p, Method m, Object[] ar ){
				Class<?> r = m.getReturnType();
				if (r == int.class) return 1; if (r == boolean.class) return false; if (r == float.class) return 0f; if (r == String.class) return ""; return null;
			}
		};
		Gdx.gl = Gdx.gl20 = (GL20) Proxy.newProxyInstance( GL20.class.getClassLoader(), new Class[]{ GL20.class }, h );
		FileUtils.setDefaultFileProperties( Files.FileType.Local, "invsave/" );
		Game.version = "4.0.2"; Game.versionCode = 922;
		TreeMap<String, int[]> hp = new TreeMap<>();
		HashMap<String, Integer> quests = new HashMap<>();
		int runs = Integer.parseInt( a[0] );
		for (int run = 0; run < runs; run++){
			boolean inv = run % 5 != 4;
			SPDSettings.challenges( (inv ? Challenges.INVERTED_DUNGEON : 0) | (run % 7 == 3 ? Challenges.STRONGER_BOSSES : 0) );
			GamesInProgress.curSlot = 1;
			GamesInProgress.selectedClass = HeroClass.values()[ run % HeroClass.values().length ];
			SPDSettings.customSeed( "" );
			int d = 0;
			try {
				Dungeon.hero = null; Dungeon.daily = false;
				Dungeon.initSeed(); Dungeon.init();
				if (InvertedDungeon.on() != inv) fail( "on()" );
				Routes.Caves cave = Routes.Caves.values()[ run % 4 ];
				int pos = 0, sou = 0;
				for (d = 1; d <= 25; d++){
					Dungeon.depth = d; Dungeon.branch = 0;
					if (d == 11) Routes.caves = cave;
					Level l = Dungeon.newLevel();
					String at = "run" + run + (inv ? " inv" : " std") + " p" + d + " " + l.getClass().getSimpleName() + " feel=" + l.feeling;
					Dungeon.level = l;
					Dungeon.hero.pos = l.entrance();
					Actor.clear();
					Actor.init();
					check( at, l, inv, d );
					for (Mob m : l.mobs){
						if (m instanceof NPC){ if (!(m instanceof Shopkeeper)) quests.merge( (inv ? "inv " : "std ") + m.getClass().getSimpleName() + " 층" + InvertedDungeon.floor( d ), 1, Integer::sum ); else quests.merge( (inv ? "inv " : "std ") + "shop 층" + InvertedDungeon.floor( d ), 1, Integer::sum ); continue; }
						if (m.HT <= 0 || m.HP > m.HT) fail( at + " hp " + m.getClass() + " " + m.HP + "/" + m.HT );
						String k = String.format( "%s %02d층 %s", inv ? "inv" : "std", InvertedDungeon.floor( d ), m.getClass().getSimpleName() );
						int[] v = hp.get( k ); if (v == null) hp.put( k, v = new int[]{ 9999, 0, 0, 0, 0, 0 } );
						v[0] = Math.min( v[0], m.HT ); v[1] = Math.max( v[1], m.HT ); v[2] = m.EXP; v[3] = m.maxLvl; v[4]++;
						try { v[5] = Math.max( v[5], Math.round( m.damageRoll() * com.shatteredpixel.shatteredpixeldungeon.actors.buffs.AscensionChallenge.statModifier( m ) ) ); } catch (Exception e){}
					}
					//저장했다 불러오기
					int en = l.entrance(), ex = l.exit(); HashMap<Integer, Integer> hts = new HashMap<>();
					for (Mob m : l.mobs) hts.put( m.pos, m.HT );
					Dungeon.saveLevel( 1 );
					Level l2 = Dungeon.loadLevel( 1 );
					if (l2.entrance() != en || l2.exit() != ex) fail( at + " stairs changed after load" );
					Dungeon.level = l2; Actor.clear(); Actor.init();
					for (Mob m : l2.mobs) if (hts.containsKey( m.pos ) && hts.get( m.pos ) != m.HT) fail( at + " HT after load " + m.getClass().getSimpleName() + " " + hts.get( m.pos ) + "->" + m.HT );
				}
				if (Dungeon.LimitedDrops.STRENGTH_POTIONS.count < 9 || Dungeon.LimitedDrops.UPGRADE_SCROLLS.count < 14) fail( "run" + run + " drops str" + Dungeon.LimitedDrops.STRENGTH_POTIONS.count + " sou" + Dungeon.LimitedDrops.UPGRADE_SCROLLS.count );
			} catch (Throwable t){
				fail( "run" + run + (inv ? " inv" : " std") + " p" + d + " cls " + GamesInProgress.selectedClass + " EX " + t );
				if (bad < 12) t.printStackTrace( System.out );
			}
		}
		for (Map.Entry<String, int[]> e : hp.entrySet()) System.out.println( "MOB " + e.getKey() + " HT" + e.getValue()[0] + "-" + e.getValue()[1] + " maxdmg" + e.getValue()[5] + " exp" + e.getValue()[2] + " maxLvl" + e.getValue()[3] + " n" + e.getValue()[4] );
		for (Map.Entry<String, Integer> e : new TreeMap<>( quests ).entrySet()) System.out.println( "NPC " + e.getKey() + " x" + e.getValue() );
		System.out.println( "RESULT bad=" + bad );
		System.exit( 0 );
	}

	static void check( String at, Level l, boolean inv, int d ){
		int en = l.entrance(), ex = l.exit();
		if (en <= 0 || (ex <= 0 && !(d == 25 && !inv))) { fail( at + " no stairs " + en + " " + ex ); return; }
		if (!inv) return;
		boolean boss = d % 5 == 1 && d > 1;
		if (Dungeon.bossLevel() != boss) fail( at + " boss flag" );
		LevelTransition te = l.getTransition( LevelTransition.Type.REGULAR_ENTRANCE ), tx = l.getTransition( LevelTransition.Type.REGULAR_EXIT );
		if (te == null || te.type != LevelTransition.Type.REGULAR_ENTRANCE || te.destDepth != d - 1) fail( at + " entrance dest" );
		if (tx == null || tx.type != LevelTransition.Type.REGULAR_EXIT || tx.destDepth != d + 1) fail( at + " exit dest" );
		for (LevelTransition t : l.transitions) if (t.type == LevelTransition.Type.SURFACE) fail( at + " surface" );
		if (!boss){
			if (l.map[en] != Terrain.EXIT) fail( at + " entrance tile " + l.map[en] );
			if (l.map[ex] != Terrain.ENTRANCE && l.map[ex] != Terrain.ENTRANCE_SP) fail( at + " exit tile " + l.map[ex] );
			boolean[] pass = new boolean[l.length()];
			for (int i = 0; i < pass.length; i++) pass[i] = l.passable[i] || l.avoid[i] || l.map[i] == Terrain.DOOR || l.map[i] == Terrain.SECRET_DOOR || l.map[i] == Terrain.BARRICADE || l.map[i] == Terrain.LOCKED_DOOR || l.map[i] == Terrain.BOOKSHELF;
			PathFinder.buildDistanceMap( en, pass );
			if (PathFinder.distance[ex] == Integer.MAX_VALUE) fail( at + " exit unreachable" );
			for (Mob m : l.mobs) if (m.pos == en) fail( at + " mob on arrival " + m.getClass() );
		}
	}
}
