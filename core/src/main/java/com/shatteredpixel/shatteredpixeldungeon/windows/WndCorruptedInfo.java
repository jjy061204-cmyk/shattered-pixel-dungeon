/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 반쯤 침식된 정보 창: 요그제바 분체를 살펴볼 때 뜸
 *  - 창 가장자리가 보랏빛 허공에 갉아 먹힌 듯 군데군데 비어 있고, 가끔 가로 줄이 지직거림
 *  - 이름이 이따금 뭉개지고, 설명 글자 일부는 지워져 있음 (열 때마다 지워지는 자리가 조금씩 다름)
 *  - 맨 아래에는 의미심장한 속삭임: 둘은 그대로, 하나는 몇 초마다 다른 문장으로 일그러지며 바뀜
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.HealthBar;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.watabou.noosa.ColorBlock;
import com.watabou.noosa.Game;
import com.watabou.noosa.Group;
import com.watabou.utils.Random;

import java.util.ArrayList;

public class WndCorruptedInfo extends Window {

	private static final int WIDTH_MAX = 150;
	private final int WIDTH;      //세로 휴대폰(135칸)에서도 틀까지 화면 안에 들어오게
	private static final int GAP = 2;

	private static final int NAME_COLOR = 0xD6A0FF;
	private static final int WHISPER_COLOR = 0xB08CFF;

	//지워진 글자 자리에 들어가는 것들
	private static final String[] GLITCH = { "■", "#", "%", "?", "/", "·", "■" };
	//영어 등에서 쓰는 도트 글꼴에는 네모와 가운뎃점이 없음
	private static final String[] GLITCH_PIXEL = { "#", "#", "%", "?", "/", "-", "#" };

	private static boolean pixelFont(){
		switch (Messages.lang()){
			case KOREAN: case JAPANESE: case CHI_SMPL: case CHI_TRAD: return false;
			default: return true;
		}
	}
	private static String block(){ return pixelFont() ? "#" : "■"; }

	private final String baseName;
	private final CharSprite image;
	private final RenderedTextBlock name;
	private final RenderedTextBlock flicker;
	private final String[] flickerLines;
	private int flickerIdx;

	private final Group erosion = new Group();
	private final ArrayList<ColorBlock> bites = new ArrayList<>();
	private final ArrayList<ColorBlock> bars = new ArrayList<>();
	private final ArrayList<ColorBlock> noise = new ArrayList<>();

	private float nameTimer = 0.6f;
	private boolean nameGlitched = false;
	private float flickerTimer = 3.2f;
	private float flickerFx = 0;
	private float barTimer = 0.5f;
	private float time = 0;

	private float nameX, nameY;
	private float bodyTop, bodyBottom;

	public WndCorruptedInfo( Mob mob, String descKey, String[] whispers, String[] flickering ) {
		super();

		WIDTH = (int) Math.min( PixelScene.landscape() ? 260 : WIDTH_MAX, PixelScene.uiCamera.width - chrome.marginHor() - 2 );
		baseName = Messages.titleCase( mob.name() );
		Random.pushGenerator( Random.Long() );

		// ── 제목: 그림 · 이름 · 체력 · 상태 ──
		image = mob.sprite();
		image.x = 0;
		image.y = 0;
		add( image );

		name = PixelScene.renderTextBlock( baseName, 9 );
		name.hardlight( NAME_COLOR );
		nameX = image.width() + GAP;
		nameY = Math.max( 0, (image.height() - 30) / 2f );
		name.setPos( nameX, nameY );
		add( name );

		float w = WIDTH - image.width() - GAP;
		name.maxWidth( (int) w );
		HealthBar health = new HealthBar();
		health.level( mob );
		health.setRect( nameX, name.bottom() + GAP + 1, w, health.height() );
		add( health );

		BuffIndicator buffs = new BuffIndicator( mob, false );
		buffs.maxBuffs = 50;
		buffs.setRect( nameX, health.bottom() + GAP, w, 8 );
		add( buffs );

		float y = Math.max( image.y + image.height(), buffs.bottom() ) + GAP * 2;

		// ── 지워진 설명 ──
		RenderedTextBlock desc = PixelScene.renderTextBlock( 6 );
		desc.text( erode( Messages.get( mob, descKey ), 0.13f ), WIDTH );
		desc.setPos( 0, y );
		add( desc );
		y = desc.bottom() + GAP * 3;
		bodyTop = desc.top();

		// ── 갈라진 줄 ──
		for (int x = 0; x < WIDTH; x += 1){
			if (Random.Int( 7 ) == 0) continue;
			ColorBlock dot = new ColorBlock( 1, 1, Random.Int( 3 ) == 0 ? 0xFF7A3CFF : 0xFF3C1E64 );
			dot.x = x;
			dot.y = y + (Random.Int( 9 ) == 0 ? (Random.Int( 2 ) == 0 ? -1 : 1) : 0);
			add( dot );
		}
		y += GAP * 3;

		// ── 속삭임: 그대로인 것 ──
		for (String wsp : whispers){
			RenderedTextBlock t = PixelScene.renderTextBlock( 6 );
			t.setHightlighting( false );
			t.text( wsp, WIDTH );
			t.hardlight( WHISPER_COLOR );
			t.setPos( 0, y );
			add( t );
			y = t.bottom() + GAP * 2;
		}

		// ── 속삭임: 몇 초마다 일그러지며 바뀌는 것 (가장 긴 문장만큼 자리를 잡아 둠) ──
		flickerLines = flickering;
		flickerIdx = Random.Int( flickering.length );
		float maxH = 0;
		RenderedTextBlock probe = PixelScene.renderTextBlock( 6 );
		probe.setHightlighting( false );
		for (String s : flickering){
			probe.text( s, WIDTH );
			maxH = Math.max( maxH, probe.height() );
		}
		probe.destroy();
		flicker = PixelScene.renderTextBlock( 6 );
		flicker.setHightlighting( false );
		flicker.text( flickering[flickerIdx], WIDTH );
		flicker.hardlight( 0xFF5A7A );
		flicker.setPos( 0, y );
		add( flicker );
		y += maxH + GAP;
		bodyBottom = y;

		resize( WIDTH, (int) y + 2 );

		// ── 침식: 창 가장자리가 갉아 먹힘 ──
		chrome.hardlight( 0.82f, 0.72f, 1f );
		float cx0 = chrome.x, cy0 = chrome.y, cw = chrome.width, ch = chrome.height;
		for (int i = 0; i < 70; i++){
			int side = Random.Int( 4 );
			float bw = Random.IntRange( 1, 5 ), bh = Random.IntRange( 1, 5 );
			ColorBlock b = new ColorBlock( bw, bh, Random.Int( 4 ) == 0 ? 0xFF5A2A9A : 0xFF0E0618 );
			switch (side){
				case 0: b.x = cx0 + Random.Float( cw - bw ); b.y = cy0 + Random.Float( 4 ) - 1; break;
				case 1: b.x = cx0 + Random.Float( cw - bw ); b.y = cy0 + ch - bh - Random.Float( 4 ) + 1; break;
				case 2: b.x = cx0 + Random.Float( 4 ) - 1; b.y = cy0 + Random.Float( ch - bh ); break;
				default: b.x = cx0 + cw - bw - Random.Float( 4 ) + 1; b.y = cy0 + Random.Float( ch - bh ); break;
			}
			erosion.add( b );
			bites.add( b );
		}
		//모서리는 크게 뜯겨 나감
		float[][] corners = { {cx0, cy0}, {cx0 + cw, cy0}, {cx0, cy0 + ch}, {cx0 + cw, cy0 + ch} };
		for (float[] c : corners){
			if (Random.Int( 3 ) == 0) continue;
			for (int k = 0; k < 9; k++){
				float bw = Random.IntRange( 2, 6 ), bh = Random.IntRange( 2, 6 );
				ColorBlock b = new ColorBlock( bw, bh, k % 4 == 0 ? 0xFF7A3CFF : 0xFF0E0618 );
				b.x = c[0] + (c[0] > cx0 ? -bw - Random.Float( 8 ) : Random.Float( 8 ));
				b.y = c[1] + (c[1] > cy0 ? -bh - Random.Float( 8 ) : Random.Float( 8 ));
				erosion.add( b );
				bites.add( b );
			}
		}
		//본문 위 지직거리는 잡티
		for (int i = 0; i < 26; i++){
			ColorBlock n = new ColorBlock( 1, 1, Random.oneOf( 0xFFB08CFF, 0xFF6AD4F0, 0xFF3C1E64 ) );
			n.x = Random.Float( WIDTH );
			n.y = bodyTop + Random.Float( Math.max( 1, bodyBottom - bodyTop ) );
			n.visible = false;
			erosion.add( n );
			noise.add( n );
		}
		for (int i = 0; i < 3; i++){
			ColorBlock bar = new ColorBlock( WIDTH, 1, i == 1 ? 0x806AD4F0 : 0x90B08CFF );
			bar.visible = false;
			erosion.add( bar );
			bars.add( bar );
		}
		add( erosion );

		Random.popGenerator();
	}

	//글자 일부를 지움
	public static String erode( String text, float amount ){
		StringBuilder sb = new StringBuilder();
		int burst = 0;
		boolean marked = false;      //_강조한 말_은 지우지 않음 (피하는 법이 읽히게)
		for (int i = 0; i < text.length(); i++){
			char c = text.charAt( i );
			if (c == '_') marked = !marked;
			if (c == '_' || marked){
				sb.append( c );
				burst = 0;
				continue;
			}
			if (Character.isWhitespace( c ) || c == '.' || c == ','){
				sb.append( c );
				continue;
			}
			if (burst > 0){
				sb.append( block() );
				burst--;
				continue;
			}
			float r = Random.Float();
			if (r < amount * 0.12f){
				//한 덩어리가 통째로 지워짐
				burst = Random.IntRange( 1, 3 );
				sb.append( block() );
			} else if (r < amount){
				sb.append( (pixelFont() ? GLITCH_PIXEL : GLITCH)[Random.Int( GLITCH.length )] );
			} else {
				sb.append( c );
			}
		}
		return sb.toString();
	}

	@Override
	public void update() {
		super.update();
		float dt = Game.elapsed;
		time += dt;

		// 이름이 이따금 뭉개짐
		nameTimer -= dt;
		if (nameTimer <= 0){
			if (nameGlitched){
				name.text( baseName );
				name.setPos( nameX, nameY );
				nameGlitched = false;
				nameTimer = Random.Float( 0.5f, 2.2f );
			} else {
				name.text( erode( baseName, 0.35f ) );
				name.setPos( nameX + Random.IntRange( -1, 1 ), nameY );
				nameGlitched = true;
				nameTimer = Random.Float( 0.06f, 0.16f );
			}
		}

		// 바뀌는 속삭임
		flickerTimer -= dt;
		if (flickerTimer <= 0){
			if (flickerFx <= 0){
				flickerFx = 0.35f;
			}
		}
		if (flickerFx > 0){
			flickerFx -= dt;
			if (flickerFx > 0){
				flicker.text( erode( flickerLines[flickerIdx], 0.55f ) );
				flicker.alpha( Random.Float( 0.4f, 1f ) );
			} else {
				flickerIdx = (flickerIdx + 1 + Random.Int( Math.max( 1, flickerLines.length - 1 ) )) % flickerLines.length;
				flicker.text( flickerLines[flickerIdx] );
				flicker.alpha( 1f );
				flickerTimer = Random.Float( 2.6f, 4.2f );
			}
			flicker.maxWidth( WIDTH );
		}

		// 가장자리 침식이 숨 쉬듯 일렁임
		for (int i = 0; i < bites.size(); i++){
			ColorBlock b = bites.get( i );
			b.alpha( 0.75f + 0.25f * (float) Math.sin( time * 2.1f + i * 0.7f ) );
		}

		// 잡티
		for (ColorBlock n : noise){
			if (Random.Int( 14 ) == 0) n.visible = !n.visible;
		}

		// 가로로 지직거리는 줄
		barTimer -= dt;
		if (barTimer <= 0){
			for (ColorBlock bar : bars) bar.visible = false;
			if (Random.Int( 3 ) != 0){
				int n = Random.IntRange( 1, bars.size() );
				for (int i = 0; i < n; i++){
					ColorBlock bar = bars.get( i );
					float bw = Random.Float( WIDTH * 0.3f, WIDTH );
					bar.size( bw, Random.Int( 3 ) == 0 ? 2 : 1 );
					bar.x = Random.Float( WIDTH - bw );
					bar.y = Random.Float( -2, height + 2 );
					bar.visible = true;
				}
				image.x = Random.IntRange( -1, 1 );
				barTimer = Random.Float( 0.06f, 0.14f );
			} else {
				image.x = 0;
				barTimer = Random.Float( 0.4f, 1.3f );
			}
		}
	}

	//요그제바 분체 전용
	public static WndCorruptedInfo forFragment( Mob mob ){
		String[] whispers = {
				Messages.get( mob, "whisper_1" ),
				Messages.get( mob, "whisper_2" )
		};
		String[] flick = {
				Messages.get( mob, "whisper_3" ),
				Messages.get( mob, "whisper_4" ),
				Messages.get( mob, "whisper_5" ),
				Messages.get( mob, "whisper_6" )
		};
		return new WndCorruptedInfo( mob, "desc", whispers, flick );
	}

	//정보 창을 열 때: 분체면 침식된 창, 아니면 원래 창
	public static Window of( Mob mob ){
		if (mob instanceof com.shatteredpixel.shatteredpixeldungeon.actors.mobs.YogFragment){
			return forFragment( mob );
		}
		return new WndInfoMob( mob );
	}
}
