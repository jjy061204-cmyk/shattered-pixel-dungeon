/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 막대 장인이 조립한 마법 막대 (12-28): 자루가 누구를 어떻게 맞힐지, 마법이 맞은 적에게 무슨 일이 생길지, 장식이 덤을 정함
 *  세 부품이 모두 같은 막대에서 온 것이면 이 클래스가 아니라 원래 막대로 되돌아감 (WandKit.assemble)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.wands;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.Statistics;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Blob;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Fire;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Blindness;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Burning;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Charm;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Chill;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Corrosion;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Cripple;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Frost;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Roots;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vulnerable;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.WandMist;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Weakness;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.effects.Beam;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.Lightning;
import com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.Surprise;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.BloodParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.LeafParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.PurpleParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.RainbowParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.SparkParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.Heap;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.EastArm;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MagesStaff;
import com.shatteredpixel.shatteredpixeldungeon.levels.Level;
import com.shatteredpixel.shatteredpixeldungeon.levels.Terrain;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.ConeAOE;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.CrystalBounce;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.BArray;
import com.watabou.utils.Bundle;
import com.watabou.utils.Callback;
import com.watabou.utils.PathFinder;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;

import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.LinkedHashMap;

public class CraftedWand extends DamageWand {

	// ── 수치 (글도 함께 고칠 것: items.wands.wandpart.*) ──
	private static final float[] CONE = { 0.5f, 1f, 1.6f };             //옻칠한 자루: 충전 1·2·3
	private static final float STACK = 0.2f, STACK_START = 0.9f;         //얼음 자루: 이어 맞힐 때마다
	private static final int   STACK_MAX = 3;
	private static final float PIERCE = 0.8f, PIERCE_MORE = 0.12f, PIERCE_MAX = 1.5f;
	private static final float AMBUSH = 1.5f;                            //수정 자루
	public  static final float MIST = 0.3f;                              //잿빛 자루: 매 턴
	public  static final int   MIST_TURNS = 4;
	private static final float REFUND = 0.3f;                            //암석 자루
	private static final float BLAST = 0.6f;                             //대리석 자루
	private static final float RUIN = 0.15f;                             //검은 자루: 해로운 효과마다
	private static final int   RUIN_MAX = 4;
	private static final float REACH = 0.9f;                             //금속 자루
	private static final float SEED = 0.5f, SEED_AGAIN = 0.25f;          //어린 나무 자루
	private static final float BLOOD = 0.08f;                            //자주색 자루: 최대 체력

	private static final float PLAIN = 1.1f;                             //장식 없음
	private static final float SILVER = 0.25f, GILDED = 0.4f, JUMP = 0.4f, LEECH = 0.15f, MEND = 0.05f;

	public WandPart base, magic, ornament, ornament2;
	private int uid = 0;                         //번갈아 쏘기를 가릴 번호

	{
		if (base == null) base = WandPart.MISSILE;
		if (magic == null) magic = WandPart.MISSILE;
		refresh();
	}

	public static CraftedWand of( WandPart base, WandPart ornament, WandPart ornament2, WandPart magic ){
		CraftedWand w = new CraftedWand();
		w.base = base;
		w.ornament = ornament;
		w.ornament2 = ornament2;
		w.magic = magic;
		w.uid = Random.Int( 1, Integer.MAX_VALUE );
		w.refresh();
		w.curCharges = w.maxCharges;
		return w;
	}

	private void refresh(){
		image = ItemSpriteSheet.Craft.wand( base, magic, ornament );
		switch (base){
			case FIRE: case DISINTEGRATION: collisionProperties = Ballistica.WONT_STOP; break;
			case CORROSION:                 collisionProperties = Ballistica.STOP_TARGET | Ballistica.STOP_SOLID; break;
			case BLAST:                     collisionProperties = Ballistica.PROJECTILE; break;
			default:                        collisionProperties = Ballistica.MAGIC_BOLT;
		}
		updateLevel();
	}

	@Override
	public int initialCharges() {
		return base == WandPart.MISSILE ? 3 : 2;
	}

	@Override
	protected int chargesPerCast() {
		if (base == WandPart.TRANSFUSION && (blood || curCharges < 1)) return 0;
		if (base != WandPart.FIRE || cursed
				|| (charger != null && charger.target != null && charger.target.buff( com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.mage.WildMagic.WildMagicTracker.class ) != null)) return 1;
		return Math.max( 1, Math.min( 3, (int) Math.ceil( curCharges * 0.3f ) ) );
	}

	@Override
	protected float chargeSpeed() {
		return 1f + SILVER * orn( WandPart.MISSILE );
	}

	// ── 피해: 마법이 정함 ──

	@Override
	public int min( int lvl ) {
		switch (magic){
			case MISSILE: case FIRE: case FROST: case DISINTEGRATION: return 2 + lvl;
			case LIGHTNING:   return 4 + lvl;
			case PRISM: case BLAST: case WARDING: return 1 + lvl;
			case EARTH:       return 4;
			case TRANSFUSION: return 3 + lvl;
			default:          return 0;
		}
	}

	@Override
	public int max( int lvl ) {
		switch (magic){
			case MISSILE:     return 8 + 2*lvl;
			case FIRE:        return 7 + 3*lvl;
			case FROST:       return 8 + 4*lvl;
			case LIGHTNING:   return 9 + 4*lvl;
			case DISINTEGRATION: return 8 + 3*lvl;
			case PRISM:       return 5 + 3*lvl;
			case BLAST:       return 3 + 3*lvl;
			case WARDING:     return 4 + 2*lvl;
			case EARTH: case TRANSFUSION: return 6 + 2*lvl;
			default:          return 0;
		}
	}

	private boolean harms(){
		return magic != WandPart.CORROSION && magic != WandPart.CORRUPTION && magic != WandPart.REGROWTH && magic != WandPart.TRANSFUSION;
	}

	// ── 겨누기 ──

	@Override
	public int collisionProperties( int target ) {
		if (!cursed && base == WandPart.WARDING && Dungeon.level.heroFOV[target]) return Ballistica.STOP_TARGET;
		return super.collisionProperties( target );
	}

	@Override
	public int targetingPos( Hero user, int dst ) {
		if (!(cursed && cursedKnown) && (base == WandPart.DISINTEGRATION || (base == WandPart.WARDING && Dungeon.level.heroFOV[dst]))) return dst;
		return super.targetingPos( user, dst );
	}

	//한 줄기로 나가는 자루만 수정맥 벽에서 튕김
	@Override
	public boolean bouncesOffCrystal() {
		switch (base){
			case MISSILE: case FROST: case EARTH: case CORRUPTION: case TRANSFUSION: return magic != WandPart.LIGHTNING;
			case PRISM: return true;
			default: return false;
		}
	}

	private int reach(){
		return 6 + 2*buffedLvl();
	}

	// ── 피로 쏘기 (자주색 자루) ──

	private boolean blood = false;

	public static int bloodCost( Hero hero ){
		return Math.max( 1, Math.round( hero.HT * BLOOD ) );
	}

	@Override
	public ArrayList<String> actions( Hero hero ) {
		ArrayList<String> actions = super.actions( hero );
		if (base == WandPart.TRANSFUSION && !actions.contains( AC_ZAP )) actions.add( AC_ZAP );
		return actions;
	}

	@Override
	public boolean tryToZap( Hero owner, int target ) {
		if (base == WandPart.TRANSFUSION && !cursed && curCharges < 1 && owner.HP <= bloodCost( owner )){
			GLog.w( Messages.get( this, "no_blood" ) );
			return false;
		}
		return super.tryToZap( owner, target );
	}

	// ── 그림 ──

	private ConeAOE cone;
	private ArrayList<Char> targets = null;      //번개·씨앗: 그림과 효과가 같은 적을 고르도록

	private static PointF center( int cell ){
		Char ch = Actor.findChar( cell );
		return ch != null && ch.sprite != null ? ch.sprite.center() : DungeonTilemap.raisedTileCenterToWorld( cell );
	}

	private void bolt( int cell, Callback callback ){
		if (magic == WandPart.LIGHTNING){
			curUser.sprite.parent.addToFront( new Lightning( curUser.sprite.center(), center( cell ), null ) );
			Sample.INSTANCE.play( Assets.Sounds.LIGHTNING );
			if (callback != null) callback.call();
		} else {
			MagicMissile.boltFromChar( curUser.sprite.parent, magic.bolt, curUser.sprite, cell, callback );
			Sample.INSTANCE.play( Assets.Sounds.ZAP );
		}
	}

	private void ray( PointF from, PointF to ){
		curUser.sprite.parent.add( magic == WandPart.PRISM ? new Beam.PrismRay( from, to, base == WandPart.DISINTEGRATION ? 1.2f : 0.8f )
				: new Beam.MagicRay( from, to, magic.color, base == WandPart.DISINTEGRATION ? 1.6f : 1.1f ) );
		Sample.INSTANCE.play( Assets.Sounds.RAY );
	}

	@Override
	protected int bounceMissile() {
		return magic.bolt;
	}

	@Override
	public void fxToWall( Ballistica bolt, Callback callback ) {
		if (base != WandPart.PRISM){
			super.fxToWall( bolt, callback );
			return;
		}
		ray( curUser.sprite.center(), CrystalBounce.facePoint( bolt ) );
		callback.call();
	}

	@Override
	public void fxBounce( PointF from, Ballistica bolt, Callback callback ) {
		if (base != WandPart.PRISM){
			super.fxBounce( from, bolt, callback );
			return;
		}
		ray( from, center( bolt.collisionPos ) );
		callback.call();
	}

	@Override
	public void fx( Ballistica bolt, Callback callback ) {
		final int cell = bolt.collisionPos;
		targets = null;
		switch (base){
			case FIRE: {
				cone = cone( bolt );
				Ballistica longest = null;
				for (Ballistica r : cone.outerRays){
					if (longest == null || r.dist > longest.dist) longest = r;
					((MagicMissile) curUser.sprite.parent.recycle( MagicMissile.class )).reset( magic.cone, curUser.sprite, r.path.get( r.dist ), null );
				}
				MagicMissile.boltFromChar( curUser.sprite.parent, magic.cone, curUser.sprite, longest == null ? cell : longest.path.get( longest.dist/2 ), callback );
				Sample.INSTANCE.play( magic == WandPart.LIGHTNING ? Assets.Sounds.LIGHTNING : Assets.Sounds.ZAP );
				break;
			}
			case LIGHTNING: {
				targets = chain( cell );
				ArrayList<Lightning.Arc> arcs = new ArrayList<>();
				PointF last = curUser.sprite.center();
				if (targets.isEmpty()) arcs.add( new Lightning.Arc( last, center( cell ) ) );
				for (Char ch : targets){
					arcs.add( new Lightning.Arc( last, ch.sprite.center() ) );
					last = ch.sprite.center();
				}
				curUser.sprite.parent.addToFront( new Lightning( arcs, null ).tint( magic.color, 1f ) );
				Sample.INSTANCE.play( Assets.Sounds.LIGHTNING );
				callback.call();
				break;
			}
			case DISINTEGRATION:
				ray( curUser.sprite.center(), DungeonTilemap.raisedTileCenterToWorld( bolt.path.get( Math.min( bolt.dist, reach() ) ) ) );
				callback.call();
				break;
			case PRISM:
				ray( curUser.sprite.center(), center( cell ) );
				callback.call();
				break;
			case WARDING:
				//떠 있는 보석처럼, 보이는 곳이면 가로막는 것 없이 그 자리에서 터짐
				CellEmitter.center( cell ).burst( MagicMissile.WardParticle.UP, 8 );
				((MagicMissile) curUser.sprite.parent.recycle( MagicMissile.class )).reset( magic.bolt, new PointF( center( cell ).x, center( cell ).y - 14 ), center( cell ), callback );
				Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.7f, 1.4f );
				break;
			case REGROWTH: {
				//첫 씨앗이 그 자리에서 터지면(콜백이 바로 불리면) targets가 비워지므로 먼저 베껴 둠
				ArrayList<Char> sown = new ArrayList<>( targets = seeds( cell ) );
				bolt( cell, callback );
				for (int i = 1; i < sown.size(); i++) bolt( sown.get( i ).pos, null );
				break;
			}
			default:
				bolt( cell, callback );
		}
	}

	@Override
	public void staffFx( MagesStaff.StaffParticle particle ) {
		magic.sample().staffFx( particle );
	}

	@Override
	public void onHit( MagesStaff staff, Char attacker, Char defender, int damage ) {
	}

	// ── 자루: 누가 맞는지 ──

	private ConeAOE cone( Ballistica bolt ){
		int n = chargesPerCast();
		return new ConeAOE( bolt, 3 + 2*n, 30 + 20*n, Ballistica.STOP_TARGET | Ballistica.STOP_SOLID | Ballistica.IGNORE_SOFT_SOLID );
	}

	//무쇠 자루: 맞은 적에서 한 칸(물 위에서는 두 칸) 안의 다른 적으로 이어짐
	private static ArrayList<Char> chain( int cell ){
		ArrayList<Char> hit = new ArrayList<>();
		Char first = Actor.findChar( cell );
		if (first == null || first == curUser) return hit;
		hit.add( first );
		for (int i = 0; i < hit.size(); i++){
			Char at = hit.get( i );
			PathFinder.buildDistanceMap( at.pos, BArray.not( Dungeon.level.solid, null ), Dungeon.level.water[at.pos] ? 2 : 1 );
			for (int c = 0; c < PathFinder.distance.length; c++){
				if (PathFinder.distance[c] == Integer.MAX_VALUE) continue;
				Char ch = Actor.findChar( c );
				if (EastArm.foe( curUser, ch ) && !hit.contains( ch )) hit.add( ch );
			}
		}
		return hit;
	}

	//어린 나무 자루: 겨눈 적과, 거기서 가까운 보이는 적 둘까지
	private static ArrayList<Char> seeds( final int cell ){
		ArrayList<Char> hit = new ArrayList<>(), more = new ArrayList<>();
		Char first = Actor.findChar( cell );
		if (first != null && first != curUser) hit.add( first );
		for (Char ch : Actor.chars()){
			if (ch != first && EastArm.foe( curUser, ch ) && Dungeon.level.heroFOV[ch.pos]
					&& new Ballistica( curUser.pos, ch.pos, Ballistica.MAGIC_BOLT ).collisionPos == ch.pos) more.add( ch );
		}
		Collections.sort( more, new Comparator<Char>() {
			@Override
			public int compare( Char a, Char b ) {
				return Float.compare( Dungeon.level.trueDistance( cell, a.pos ), Dungeon.level.trueDistance( cell, b.pos ) );
			}
		} );
		for (int i = 0; i < 2 && i < more.size(); i++) hit.add( more.get( i ) );
		return hit;
	}

	private int lastFoe = 0, stacks = 0;
	private float lastTurn = -100;

	//얼음 자루: 10턴 안에 같은 적을 다시 맞히면 위력이 쌓임
	private float stacked( Char ch ){
		float now = Statistics.duration + Actor.now();
		stacks = ch.id() == lastFoe && Math.abs( now - lastTurn ) <= 10 ? Math.min( STACK_MAX, stacks + 1 ) : 0;
		lastFoe = ch.id();
		lastTurn = now;
		return STACK_START + STACK * stacks;
	}

	private float ruin( Char ch ){
		int n = 0;
		for (Buff b : ch.buffs()) if (b.type == Buff.buffType.NEGATIVE) n++;
		return 1f + RUIN * Math.min( RUIN_MAX, n );
	}

	private int refund = 0;

	@Override
	public void onZap( Ballistica bolt ) {
		int cell = bolt.collisionPos;
		float k = power();
		LinkedHashMap<Char, Float> hits = new LinkedHashMap<>();
		Char main = Actor.findChar( cell );
		if (main == curUser) main = null;

		if (base == WandPart.TRANSFUSION && curCharges < 1){
			blood = true;
			int cost = Math.min( curUser.HP - 1, bloodCost( curUser ) );
			if (cost > 0){
				curUser.HP -= cost;
				curUser.sprite.showStatusWithIcon( CharSprite.NEGATIVE, Integer.toString( cost ), FloatingText.HEALING );
				curUser.sprite.emitter().burst( BloodParticle.BURST, 8 );
			}
		}

		switch (base){
			case MISSILE: case EARTH: case TRANSFUSION:
				if (main != null) hits.put( main, k );
				break;
			case FIRE: {
				if (cone == null) cone = cone( bolt );
				float c = k * CONE[Math.min( 3, chargesPerCast() ) - 1];
				for (int at : cone.cells){
					if (at == curUser.pos) continue;
					if (Dungeon.level.map[at] == Terrain.DOOR){
						Level.set( at, Terrain.OPEN_DOOR );
						GameScene.updateMap( at );
					}
					Char ch = Actor.findChar( at );
					if (ch != null && ch != curUser && (ch == main || EastArm.foe( curUser, ch ))) hits.put( ch, c );
				}
				cone = null;
				break;
			}
			case FROST:
				if (main != null) hits.put( main, k * stacked( main ) );
				break;
			case LIGHTNING: {
				ArrayList<Char> list = targets != null ? targets : chain( cell );
				float each = Dungeon.level.water[cell] || list.isEmpty() ? 1f : 0.4f + 0.6f/list.size();
				for (Char ch : list) hits.put( ch, k * each );
				break;
			}
			case DISINTEGRATION: {
				int walls = 2;
				boolean burned = false;
				ArrayList<Char> list = new ArrayList<>();
				for (int at : bolt.subPath( 1, Math.min( reach(), bolt.dist ) )){
					Char ch = Actor.findChar( at );
					if (ch != null && ch != curUser && !(ch instanceof Mob && ((Mob) ch).state == ((Mob) ch).PASSIVE && !(Dungeon.level.mapped[at] || Dungeon.level.visited[at]))) list.add( ch );
					if (Dungeon.level.solid[at]) walls++;
					if (Dungeon.level.flamable[at]){
						Dungeon.level.destroy( at );
						GameScene.updateMap( at );
						burned = true;
					}
				}
				if (burned) Dungeon.observe();
				float p = Math.min( PIERCE_MAX, PIERCE + PIERCE_MORE * Math.max( 0, list.size() - 1 + (list.isEmpty() ? 0 : walls/3) ) );
				for (Char ch : list) hits.put( ch, k * p );
				break;
			}
			case PRISM:
				WandOfPrismaticLight.affectMap( bolt, bolt.dist );
				WandOfPrismaticLight.lightUp( curUser, buffedLvl() );
				if (main != null){
					boolean unseen = main instanceof Mob && ((Mob) main).surprisedBy( curUser );
					if (unseen) Surprise.hit( main );
					hits.put( main, k * (unseen ? AMBUSH : 1f) );
				}
				break;
			case CORROSION:
				WandMist.spread( curUser, this, cell, k );
				break;
			case BLAST:
				Sample.INSTANCE.play( Assets.Sounds.BLAST );
				WandOfBlastWave.BlastWave.blast( cell, 3, magic.color );
				if (main != null) hits.put( main, k * BLAST );
				for (Char ch : EastArm.around( curUser, cell )) hits.put( ch, k * BLAST );
				break;
			case CORRUPTION:
				if (main != null) hits.put( main, k * ruin( main ) );
				break;
			case WARDING:
				if (main != null) hits.put( main, k * REACH );
				break;
			case REGROWTH: {
				ArrayList<Char> list = targets != null ? targets : seeds( cell );
				for (Char ch : list) hits.put( ch, k * SEED );
				if (main != null && !list.isEmpty()) hits.put( main, k * (SEED + SEED_AGAIN * (3 - list.size())) );
				break;
			}
		}
		targets = null;

		if (orn( WandPart.EARTH ) > 0){
			int shield = Math.round( (3 + buffedLvl()) * orn( WandPart.EARTH ) );
			Buff.affect( curUser, Barrier.class ).setShield( shield );
			curUser.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( shield ), FloatingText.SHIELDING );
		}
		if (base == WandPart.EARTH && !hits.isEmpty() && Random.Float() < REFUND){
			refund++;
			curUser.sprite.centerEmitter().burst( MagicMissile.EarthParticle.ATTRACT, 8 );
		}

		if (base != WandPart.CORROSION) resolve( curUser, hits, cell, true );
	}

	@Override
	public void wandUsed() {
		super.wandUsed();
		blood = false;
		if (refund > 0){
			curCharges = Math.min( maxCharges, curCharges + refund );
			refund = 0;
			updateQuickslot();
		}
	}

	//장식·특성에 따른 이번 발의 위력
	private float power(){
		float k = ornament == null && ornament2 == null ? PLAIN : 1f;
		if (curCharges >= maxCharges) k *= 1f + GILDED * orn( WandPart.FIRE );
		int pts = curUser.pointsInTalent( Talent.ALTERNATING_CAST );
		if (pts > 0){
			LastWand last = curUser.buff( LastWand.class );
			if (last != null && last.uid != uid) k *= 1f + 0.1f*pts;
			Buff.prolong( curUser, LastWand.class, LastWand.DURATION ).uid = uid;
		}
		return k;
	}

	//장식의 세기: 첫째는 그대로, 특성으로 단 둘째는 50/75/100%
	private float orn( WandPart p ){
		if (ornament == p) return 1f;
		if (ornament2 == p && Dungeon.hero != null) return doubled( Dungeon.hero );
		return 0f;
	}

	public static float doubled( Hero hero ){
		int pts = hero.pointsInTalent( Talent.LAYERED_ORNAMENT );
		return pts <= 0 ? 0f : 0.25f + 0.25f*pts;
	}

	// ── 마법: 맞은 이에게 일어나는 일 ──

	//first: 안개가 이어지는 동안에는 처음 한 번만 덤이 붙음
	public void resolve( Hero user, LinkedHashMap<Char, Float> hits, int cell, boolean first ){
		curUser = user;
		if (first) ground( cell );
		if (first && magic == WandPart.WARDING) WandOfWarding.conjure( user, cell, buffedLvl(), 2 + level() );

		int dealt = 0;
		boolean killed = false, main = true;
		for (Char ch : new ArrayList<>( hits.keySet() )){
			if (!ch.isAlive()) continue;
			float k = hits.get( ch );
			boolean foe = ch.alignment != Char.Alignment.ALLY;
			//아군은 해치지 않음 (이식의 마법만 아군에게도 닿음)
			if (!foe && magic != WandPart.TRANSFUSION) continue;
			int before = ch.HP + ch.shielding();
			affect( ch, k, main && first );
			if (foe){
				if (first && ch.isAlive()) curse( ch, k, main );
				dealt += Math.max( 0, before - Math.max( 0, ch.HP ) - ch.shielding() );
				if (!ch.isAlive()) killed = true;
				if (main && first && orn( WandPart.LIGHTNING ) > 0) killed |= jump( ch, k * JUMP * orn( WandPart.LIGHTNING ), hits );
			}
			main = false;
		}

		if (dealt > 0 && orn( WandPart.TRANSFUSION ) > 0) heal( user, Math.max( 1, Math.round( dealt * LEECH * orn( WandPart.TRANSFUSION ) ) ) );
		if (killed && orn( WandPart.REGROWTH ) > 0){
			heal( user, Math.max( 1, Math.round( user.HT * MEND * orn( WandPart.REGROWTH ) ) ) );
			if (first) refund++;
			else gainCharge( 1 );
			user.sprite.emitter().burst( LeafParticle.GENERAL, 6 );
		}
	}

	private static void heal( Char ch, int amount ){
		amount = Math.min( amount, ch.HT - ch.HP );
		if (amount <= 0) return;
		ch.HP += amount;
		if (ch.sprite != null) ch.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( amount ), FloatingText.HEALING );
	}

	//휘어진 지침: 맞은 적 곁의 다른 적 하나에게 튐
	private boolean jump( Char from, float k, LinkedHashMap<Char, Float> hits ){
		Char best = null;
		for (Char ch : Actor.chars()){
			if (hits.containsKey( ch ) || !EastArm.foe( curUser, ch ) || Dungeon.level.distance( from.pos, ch.pos ) > 2) continue;
			if (new Ballistica( from.pos, ch.pos, Ballistica.STOP_TARGET | Ballistica.STOP_SOLID ).collisionPos != ch.pos) continue;
			if (best == null || Dungeon.level.trueDistance( from.pos, ch.pos ) < Dungeon.level.trueDistance( from.pos, best.pos )) best = ch;
		}
		if (best == null) return false;
		if (from.sprite != null && best.sprite != null && from.sprite.parent != null)
			from.sprite.parent.addToFront( new Lightning( from.sprite.center(), best.sprite.center(), null ).tint( magic.color, 0.9f ) );
		affect( best, k, false );
		return !best.isAlive();
	}

	//금테와 해골 장식
	private void curse( Char ch, float k, boolean main ){
		float push = orn( WandPart.BLAST ) * (1 + buffedLvl()/4f), skull = orn( WandPart.CORRUPTION );
		if (skull > 0 && main){
			float turns = Math.max( 2, (3 + buffedLvl()/3f) * skull );
			ArrayList<Class<? extends FlavourBuff>> left = new ArrayList<>();
			if (ch.buff( Weakness.class ) == null)   left.add( Weakness.class );
			if (ch.buff( Vulnerable.class ) == null) left.add( Vulnerable.class );
			if (ch.buff( Cripple.class ) == null)    left.add( Cripple.class );
			if (ch.buff( Blindness.class ) == null)  left.add( Blindness.class );
			if (!left.isEmpty()) Buff.prolong( ch, Random.element( left ), turns );
		}
		if (magic == WandPart.BLAST) push += (2 + buffedLvl()/2f) * k;
		if (push >= 0.5f) shove( ch, Math.round( push ) );
	}

	private void shove( Char ch, int dist ){
		if (ch.pos == curUser.pos || (Dungeon.level.pit[ch.pos] && !ch.flying)) return;
		Ballistica b = new Ballistica( curUser.pos, ch.pos, Ballistica.WONT_STOP );
		int i = b.path.indexOf( ch.pos );
		if (i == -1 || i + 1 >= b.path.size()) return;
		WandOfBlastWave.throwChar( ch, new Ballistica( ch.pos, b.path.get( i + 1 ), Ballistica.MAGIC_BOLT ), dist, false, true, magic.sample() );
	}

	//맞은 자리의 바닥
	private void ground( int cell ){
		Char ch = Actor.findChar( cell );
		switch (magic){
			case FROST: {
				Heap heap = Dungeon.level.heaps.get( cell );
				if (heap != null) heap.freeze();
				Fire fire = (Fire) Dungeon.level.blobs.get( Fire.class );
				if (fire != null && fire.volume > 0) fire.clear( cell );
				break;
			}
			case FIRE:
				if (!Dungeon.level.adjacent( curUser.pos, cell ) || Dungeon.level.flamable[cell]) GameScene.add( Blob.seed( cell, 2, Fire.class ) );
				break;
			case REGROWTH:
				for (int i : PathFinder.NEIGHBOURS9){
					int c = cell + i, t = Dungeon.level.map[c];
					if (t == Terrain.EMPTY || t == Terrain.EMPTY_DECO || t == Terrain.EMBERS){
						Level.set( c, Terrain.GRASS );
						GameScene.updateMap( c );
					}
				}
				CellEmitter.get( cell ).burst( LeafParticle.LEVEL_SPECIFIC, 8 );
				break;
		}
		if (ch == null && base != WandPart.WARDING) Dungeon.level.pressCell( cell );
	}

	//작은 피해도 평균이 맞도록 소수점은 확률로
	private static int scaled( float v ){
		return (int) v + (Random.Float() < v - (int) v ? 1 : 0);
	}

	private void hurt( Char ch, float dmg ){
		ch.damage( scaled( dmg ), magic.sample() );
	}

	private void affect( Char ch, float k, boolean main ){
		int lvl = Math.max( 0, buffedLvl() );
		boolean ally = ch.alignment == Char.Alignment.ALLY;
		if (ch.sprite == null) return;
		if (magic == WandPart.FROST && ch.buff( Frost.class ) != null) return;        //얼어붙은 적에게는 원래 서리의 막대처럼 통하지 않음
		wandProc( ch, Math.max( 1, chargesPerCast() ) );
		switch (magic){
			case MISSILE:
				hurt( ch, damageRoll() * k );
				ch.sprite.burst( 0xFFFFFFFF, lvl/2 + 2 );
				Sample.INSTANCE.play( Assets.Sounds.HIT_MAGIC, 1, Random.Float( 0.87f, 1.15f ) );
				for (Charger c : curUser.buffs( Charger.class )){
					if (c.wand() != this && (c.wand().buffedLvl() < lvl || curUser.buff( WandOfMagicMissile.MagicCharge.class ) != null)){
						Buff.prolong( curUser, WandOfMagicMissile.MagicCharge.class, WandOfMagicMissile.MagicCharge.DURATION ).setup( this );
						break;
					}
				}
				break;
			case FIRE:
				hurt( ch, damageRoll() * k );
				if (ch.isAlive()) Buff.affect( ch, Burning.class ).reignite( ch );
				Sample.INSTANCE.play( Assets.Sounds.BURNING, 0.8f );
				break;
			case FROST: {
				Chill chill = ch.buff( Chill.class );
				float mult = chill == null ? 1f : (float) Math.pow( 0.9333f, Math.min( 10, chill.cooldown() ) );
				hurt( ch, damageRoll() * k * mult );
				ch.sprite.burst( 0xFF99CCFF, lvl/2 + 2 );
				if (ch.isAlive()) Buff.affect( ch, Chill.class, Math.max( 1, ((Dungeon.level.water[ch.pos] ? 4 : 2) + lvl) * Math.min( 1.5f, k ) ) );
				Sample.INSTANCE.play( Assets.Sounds.HIT_MAGIC, 1, 1.1f * Random.Float( 0.87f, 1.15f ) );
				break;
			}
			case LIGHTNING:
				ch.sprite.centerEmitter().burst( SparkParticle.FACTORY, 3 );
				ch.sprite.flash();
				hurt( ch, damageRoll() * k );
				break;
			case DISINTEGRATION:
				ch.sprite.centerEmitter().burst( PurpleParticle.BURST, 4 );
				hurt( ch, damageRoll() * k );
				if (ch.isAlive()) Buff.prolong( ch, Vulnerable.class, 3f );
				break;
			case PRISM: {
				boolean unholy = ch.properties().contains( Char.Property.DEMONIC ) || ch.properties().contains( Char.Property.UNDEAD );
				if (Random.Int( 5 + lvl ) >= 3) Buff.prolong( ch, Blindness.class, Math.max( 1, (2f + lvl*0.333f) * Math.min( 1f, k ) ) );
				if (unholy) ch.sprite.emitter().start( ShadowParticle.UP, 0.05f, 10 );
				else ch.sprite.centerEmitter().burst( RainbowParticle.BURST, 8 );
				hurt( ch, damageRoll() * k * (unholy ? 1.333f : 1f) );
				break;
			}
			case CORROSION:
				Buff.affect( ch, Corrosion.class ).set( 4f, Math.max( 1, Math.round( (2 + lvl) * k ) ), WandOfCorrosion.class );
				CellEmitter.get( ch.pos ).burst( Speck.factory( Speck.CORROSION ), 4 );
				if (main) Sample.INSTANCE.play( Assets.Sounds.GAS );
				break;
			case EARTH: {
				float dmg = damageRoll() * k;
				ch.sprite.centerEmitter().burst( MagicMissile.EarthParticle.BURST, 5 );
				hurt( ch, dmg );
				WandOfLivingEarth.shield( curUser, lvl, Math.max( 1, Math.round( dmg/2f ) ) );
				Sample.INSTANCE.play( Assets.Sounds.HIT_MAGIC, 1, 0.8f * Random.Float( 0.87f, 1.15f ) );
				break;
			}
			case BLAST:
				hurt( ch, damageRoll() * k );
				if (main && base != WandPart.BLAST){
					WandOfBlastWave.BlastWave.blast( ch.pos, 1.5f );
					Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.7f, 1.2f );
				}
				break;
			case CORRUPTION:
				if (ch instanceof Mob) new Corruptor( this, k ).corrupt( (Mob) ch );
				Sample.INSTANCE.play( Assets.Sounds.HIT_MAGIC, 1, 0.8f * Random.Float( 0.87f, 1.15f ) );
				break;
			case WARDING:
				ch.sprite.emitter().burst( MagicMissile.WardParticle.UP, 4 );
				hurt( ch, damageRoll() * k );
				break;
			case REGROWTH:
				Buff.prolong( ch, Roots.class, Math.max( 1, (3 + lvl/2f) * Math.min( 1.5f, k ) ) );
				if (main) heal( curUser, 2 + lvl/2 );
				break;
			case TRANSFUSION:
				if (ally){
					int heal = Math.round( (4 + 3*lvl) * k ), over = Math.max( 0, ch.HP + heal - ch.HT );
					heal( ch, heal );
					if (over > 0) Buff.affect( ch, Barrier.class ).setShield( over );
					ch.sprite.emitter().burst( Speck.factory( Speck.HEALING ), 3 );
					break;
				}
				if (main) {
					int shield = Math.round( (5 + lvl) * Math.min( 1.5f, k ) );
					Buff.affect( curUser, Barrier.class ).setShield( shield );
					curUser.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( shield ), FloatingText.SHIELDING );
				}
				if (!ch.properties().contains( Char.Property.UNDEAD )){
					Charm charm = Buff.affect( ch, Charm.class, Math.max( 1, Charm.DURATION/2f * Math.min( 1f, k ) ) );
					charm.object = curUser.id();
					charm.ignoreHeroAllies = true;
					ch.sprite.centerEmitter().start( Speck.factory( Speck.HEART ), 0.2f, 3 );
				} else {
					hurt( ch, damageRoll() * k );
					ch.sprite.emitter().start( ShadowParticle.UP, 0.05f, 10 );
				}
				break;
		}
	}

	//타락의 마법 막대와 같은 판정을, 이 막대의 강화 수치와 자루의 세기로
	private static class Corruptor extends WandOfCorruption {
		private final int lvl;
		private final float force;
		Corruptor( CraftedWand from, float force ){
			lvl = from.buffedLvl();
			this.force = force;
		}
		@Override
		protected float power( Mob enemy ) { return super.power( enemy ) * force; }
		@Override
		public int buffedLvl() { return lvl; }
	}

	//번갈아 쏘기: 마지막으로 쏜 막대
	public static class LastWand extends FlavourBuff {
		public static final float DURATION = 10f;
		private int uid = 0;
		@Override
		public void storeInBundle( Bundle bundle ) {
			super.storeInBundle( bundle );
			bundle.put( "uid", uid );
		}
		@Override
		public void restoreFromBundle( Bundle bundle ) {
			super.restoreFromBundle( bundle );
			uid = bundle.getInt( "uid" );
		}
	}

	// ── 글 ──

	@Override
	public String name() {
		return Messages.get( this, "name", base.baseWord(), magic.magicName() );
	}

	@Override
	public String staffName() {
		return Messages.get( this, "staff_name", base.baseWord(), magic.magicName() );
	}

	@Override
	public String statsDesc() {
		int lvl = levelKnown ? buffedLvl() : 0;
		StringBuilder s = new StringBuilder();
		s.append( Messages.get( this, "part_base", base.baseName() ) ).append( ' ' ).append( base.baseDesc() );
		if (ornament == null && ornament2 == null) s.append( "\n\n" ).append( Messages.get( this, "part_plain" ) );
		if (ornament != null) s.append( "\n\n" ).append( Messages.get( this, "part_orn", ornament.ornamentName() ) ).append( ' ' ).append( ornament.ornamentDesc() );
		if (ornament2 != null) s.append( "\n\n" ).append( Messages.get( this, "part_orn2", ornament2.ornamentName(), Math.round( 100 * doubled( Dungeon.hero ) ) ) ).append( ' ' ).append( ornament2.ornamentDesc() );
		s.append( "\n\n" ).append( Messages.get( this, "part_magic", magic.magicName() ) ).append( ' ' ).append( magic.magicDesc() );
		if (harms()) s.append( ' ' ).append( Messages.get( this, "part_damage", min( lvl ), max( lvl ) ) );
		return s.toString();
	}

	@Override
	public String upgradeStat1( int level ) {
		return harms() ? super.upgradeStat1( level ) : null;
	}

	@Override
	public int value() {
		return super.value();
	}

	private static final String BASE = "part_base", MAGIC = "part_magic", ORN = "part_orn", ORN2 = "part_orn2", UID = "uid", STACKS = "stacks", FOE = "last_foe", TURN = "last_turn";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( BASE, base );
		bundle.put( MAGIC, magic );
		if (ornament != null) bundle.put( ORN, ornament );
		if (ornament2 != null) bundle.put( ORN2, ornament2 );
		bundle.put( UID, uid );
		bundle.put( STACKS, stacks );
		bundle.put( FOE, lastFoe );
		bundle.put( TURN, lastTurn );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		//충전 한도가 자루에 달렸으므로 부품부터 읽음
		base = bundle.getEnum( BASE, WandPart.class );
		magic = bundle.getEnum( MAGIC, WandPart.class );
		ornament = bundle.contains( ORN ) ? bundle.getEnum( ORN, WandPart.class ) : null;
		ornament2 = bundle.contains( ORN2 ) ? bundle.getEnum( ORN2, WandPart.class ) : null;
		uid = bundle.getInt( UID );
		stacks = bundle.getInt( STACKS );
		lastFoe = bundle.getInt( FOE );
		lastTurn = bundle.getFloat( TURN );
		super.restoreFromBundle( bundle );
		int c = curCharges;
		refresh();
		curCharges = c;
	}
}
